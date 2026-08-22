# SceneCheck

**Human-centered agentic pre-production for filmmakers.**

> Most AI filmmaking tools focus on generating content. SceneCheck focuses
> on helping the humans who actually have to produce it.

SceneCheck converts a screenplay into an actionable production-readiness
plan: cast, locations, props, wardrobe, vehicles, animals, equipment,
weather, stunts, safety, accessibility, and scheduling constraints -- plus
real external research and concrete recommendations. AI never silently
changes the production plan. Every significant recommendation requires an
explicit human decision: **Approve, Modify, Reject, or Why?**

Built for **Agentic Cinema: The Blockbuster Hackathon** (Parallel track).

---

## The Problem

Turning a screenplay into an operational shoot plan means reading every
scene by hand and pulling out every character, location requirement, prop,
safety concern, special equipment need, and scheduling constraint. It's slow
and easy to get wrong -- a missed detail (an unrailed rooftop, a scene that
needs a street closure permit, an animal with no handler noted) becomes a
production-day problem.

## The Solution

SceneCheck runs a screenplay through a deterministic, five-agent pipeline
that extracts structure, assesses risk, researches real-world production
context where it matters, and proposes recommendations -- while keeping a
human filmmaker as the final decision-maker at every step.

## Human-Centered AI

This isn't a chatbot. It's a dashboard built around one architectural rule:

**AI detects. AI reasons. AI researches. AI recommends. Human decides.**

Every recommendation in the UI carries a real status
(`PENDING`/`APPROVED`/`MODIFIED`/`REJECTED`), a "Why is this flagged?"
explanation with script evidence and sources, and a readiness score that is
explicitly labeled as a transparent heuristic, not an objective metric.

## How It Works

```mermaid
flowchart LR
    A[Screenplay] --> B[ScriptParserAgent]
    B --> C[ProductionBreakdownAgent]
    C --> D[RiskAndConstraintAgent]
    D --> E{Research needed?}
    E -- yes --> F[ProductionResearchAgent<br/>Parallel Search]
    E -- no --> G
    F --> G[RecommendationAgent]
    G --> H[Human Review<br/>Approve / Modify / Reject / Why]
    H --> I[Production Plan]
```

The research step is **deterministic, not model-decided**: a scene only
triggers a Parallel Search call if it's HIGH/CRITICAL risk, the production
has a city set, or the scene text matches location/element keywords
(streets, parks, transit, rooftops, water, fire, weapons, animals, drones,
vehicles, crowds). See
[`backend/app/agents/production_research.py`](backend/app/agents/production_research.py).

## Architecture

```mermaid
flowchart TB
    subgraph Frontend [Next.js / TypeScript / Tailwind]
        UI[Dashboard, Scene Detail,<br/>Live Progress, Final Plan]
    end

    subgraph Backend [FastAPI]
        API[REST + SSE API]
        ORCH[Deterministic Orchestrator]
        A1[ScriptParserAgent]
        A2[ProductionBreakdownAgent]
        A3[RiskAndConstraintAgent]
        A4[ProductionResearchAgent]
        A5[RecommendationAgent]
        EP[Deterministic error-prevention scanner]
    end

    subgraph Google Cloud
        VX[Vertex AI / Gemini]
        FS[Firestore]
        GCS[Cloud Storage]
        CR[Cloud Run]
    end

    PAR[Parallel Search API]

    UI <--> API
    API --> ORCH
    ORCH --> A1 --> A2 --> A3 --> A4 --> A5
    A3 --> EP
    A1 & A2 & A3 & A5 -.Gemini calls.-> VX
    A4 -.real-time search.-> PAR
    API --> FS
    API --> GCS
    Backend -. deploys to .-> CR
```

Every agent is a separate, typed, single-responsibility module -- the
pipeline is plain Python control flow (`orchestrator.py`), not a single
prompt asking Gemini to "analyze this screenplay." Live progress streams to
the frontend over Server-Sent Events, one event per real step transition.

## Built With

**Google Cloud / AI:** Gemini via the Google Gen AI SDK (Vertex AI runtime),
Cloud Storage, Firestore, Cloud Run.
**Partner integration:** Parallel Search API (`parallel-web` SDK).
**Backend:** Python, FastAPI, Pydantic.
**Frontend:** Next.js (App Router), TypeScript, Tailwind CSS.

## Parallel Integration

`ProductionResearchAgent`
([`backend/app/agents/production_research.py`](backend/app/agents/production_research.py))
is the only place research decisions are made, and
[`backend/app/integrations/parallel_search.py`](backend/app/integrations/parallel_search.py)
is the only place Parallel is called. Deterministic triggers decide *when*
to search (see above); when triggered, it calls the official `parallel-web`
SDK's `client.search(objective=..., search_queries=[...])` against the real
Search API, and every result (title, URL, domain, summary, provider,
timestamp) is persisted per-scene and shown in the UI with a citation link.
Structured logs record every call as `{"event": "parallel_search",
"research_provider": "parallel", ...}`.

If `PARALLEL_API_KEY` is unset, research calls raise a clear
`ParallelNotConfiguredError` that the orchestrator turns into a visible "external
research unavailable" state -- scene analysis still completes. A
dev-only mock mode (`ALLOW_RESEARCH_MOCK=true`) exists purely so the frontend
can be built without a key; every mock result is tagged
`parallel_mock_dev_only` and it is never selected when a real key is
present. It defaults to `false` and should never be enabled in production.

## Human-Centered Design Principles

| Principle | Where it shows up |
|---|---|
| **Visibility of system status** | Live SSE-driven step list on the analysis page -- real backend stage transitions, not a fake timer |
| **Feedback** | Toast confirmations on upload, approve, modify, reject, and Why; readiness score recomputes immediately after every decision |
| **User control** | Every recommendation is PENDING until a human Approves, Modifies, or Rejects it -- nothing enters the final plan automatically |
| **Explainability** | "Why is this flagged?" on every recommendation: script evidence, reasoning, external sources, labeled AI confidence estimate |
| **Error prevention** | A deterministic (non-LLM) checklist scans every scene for stunts-without-a-safety-note, weapons, fire, water, rooftops, child performers, crowds, and missing accessibility info |
| **Recognition over recall** | Scene cards, risk badges, chips, filters -- the screenplay becomes scannable structure, not a wall of prose |
| **Human-in-the-loop** | Architectural rule, enforced in the data model: every `Recommendation` carries `status`, `original_recommendation`, and `final_decision` fields that make AI-vs-human explicit everywhere, including the final plan |

## Run Locally

Requires Python 3.11+ (3.9 also works, see note below), Node 20+, and either
a Gemini API key or a GCP project for Vertex AI, plus a Parallel API key.

```bash
git clone <this-repo>
cd scenecheck
cp .env.example backend/.env
cp frontend/.env.example frontend/.env.local
# edit backend/.env with your GOOGLE_CLOUD_PROJECT (or GEMINI_API_KEY)
# and PARALLEL_API_KEY

make install
make backend    # terminal 1 -- http://localhost:8000
make frontend   # terminal 2 -- http://localhost:3000
```

Or with Docker:

```bash
docker compose up --build
```

Open http://localhost:3000, click **Try Demo Screenplay**, and watch the
live agent progress run.

> **Python 3.9 note:** this repo was developed against 3.9 and works there
> with the `eval_type_backport` package (already in `requirements.txt`) to
> support modern `X | None` type hints. 3.11+ is recommended and needs no
> workaround.

## Environment Variables

See [`.env.example`](.env.example) (backend) and
[`frontend/.env.example`](frontend/.env.example) (frontend) for the full,
commented list. Summary:

| Variable | Purpose |
|---|---|
| `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `GOOGLE_GENAI_USE_VERTEXAI` | Vertex AI runtime path for Gemini (production default) |
| `GEMINI_API_KEY` | Local-dev alternative to Vertex AI -- still calls the real Gemini API |
| `GOOGLE_APPLICATION_CREDENTIALS` | Service-account key for local dev (Cloud Run uses its own identity instead) |
| `GCS_BUCKET` | Cloud Storage bucket for uploaded screenplays (falls back to local disk if unset) |
| `USE_FIRESTORE`, `FIRESTORE_DATABASE` | Enable the Firestore data store (falls back to an in-memory store if unset) |
| `PARALLEL_API_KEY` | Required for real Parallel Search calls |
| `ALLOW_RESEARCH_MOCK` | Dev-only, clearly-labeled mock research when no Parallel key is set -- never `true` in production |
| `NEXT_PUBLIC_API_URL` | Frontend: URL of the backend API |

## Deployment

Full Cloud Run + Vertex AI + Firestore + Cloud Storage walkthrough with
copy-pasteable `gcloud` commands: [`docs/DEPLOY_GOOGLE_CLOUD.md`](docs/DEPLOY_GOOGLE_CLOUD.md).

## Testing

```bash
# Backend: 40 tests -- schema validation, readiness scoring, risk
# checklist, research triggers, recommendation state transitions, API
cd backend && source .venv/bin/activate && python -m pytest tests/ -q

# Frontend: filter/search logic and utility unit tests
cd frontend && npx vitest run

# End-to-end smoke test against a running backend
./scripts/smoke_test.sh
```

## Demo

Included demo screenplay: [`samples/demo_screenplay.fountain`](samples/demo_screenplay.fountain)
("The Last Delivery") -- a 5-scene short-film script written to trigger a
night traffic scene, a critical-risk unrailed rooftop, a mobility-aid-heavy
crowd scene, and a public-riverfront permit trigger, so a "Try Demo
Screenplay" run shows the full range of what SceneCheck catches. Scripted
walkthrough: [`docs/DEMO_SCRIPT_3_MINUTES.md`](docs/DEMO_SCRIPT_3_MINUTES.md).

## Hackathon Compliance

Full, honestly-graded requirement matrix (nothing marked complete unless
it's genuinely implemented or just waiting on your own credentials/actions):
[`docs/HACKATHON_REQUIREMENTS.md`](docs/HACKATHON_REQUIREMENTS.md).
Functional audit checklist: [`docs/FINAL_AUDIT.md`](docs/FINAL_AUDIT.md).
Devpost draft: [`docs/DEVPOST_SUBMISSION.md`](docs/DEVPOST_SUBMISSION.md).

## License

[MIT](LICENSE)
