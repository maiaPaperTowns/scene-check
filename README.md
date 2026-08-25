<div align="center">

# 🎬 SceneCheck

**Human-centered agentic pre-production for filmmakers.**

*AI recommends. You decide.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](backend/requirements.txt)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128-009688?logo=fastapi&logoColor=white)](backend/requirements.txt)
[![Next.js](https://img.shields.io/badge/Next.js-15.5-000000?logo=nextdotjs&logoColor=white)](frontend/package.json)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?logo=typescript&logoColor=white)](frontend/package.json)
[![Gemini](https://img.shields.io/badge/Gemini-Vertex%20AI-4285F4?logo=googlecloud&logoColor=white)](backend/app/integrations/gemini.py)
[![Parallel](https://img.shields.io/badge/Search-Parallel%20API-FF6B4A)](backend/app/integrations/parallel_search.py)

Built for **Agentic Cinema: The Blockbuster Hackathon** (Parallel track)

**🔴 Live app:** [frontend-kappa-jet-43.vercel.app](https://frontend-kappa-jet-43.vercel.app) &nbsp;|&nbsp; **API:** [scenecheck-backend.onrender.com](https://scenecheck-backend.onrender.com/api/health)

[Getting Started](#-getting-started) •
[Architecture](#-architecture) •
[Demo](#-demo) •
[Hackathon Docs](#-hackathon-documentation) •
[Contributing](#-contributing)

</div>

---

## 📖 Table of Contents

- [The Problem](#the-problem)
- [The Solution](#the-solution)
- [Human-Centered AI](#-human-centered-ai)
- [Key Features](#-key-features)
- [How It Works](#how-it-works)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Parallel Integration](#-parallel-integration)
- [Human-Centered Design Principles](#-human-centered-design-principles)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Quickstart](#quickstart)
  - [Environment Variables](#environment-variables)
  - [Docker](#docker)
- [Project Structure](#-project-structure)
- [API Reference](#-api-reference)
- [Testing](#-testing)
- [Demo](#-demo)
- [Deployment](#-deployment)
- [Hackathon Documentation](#-hackathon-documentation)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

---

## The Problem

Turning a screenplay into an operational shoot plan means reading every
scene by hand and pulling out every character, location requirement, prop,
safety concern, special equipment need, and scheduling constraint. It's
slow, tedious, and easy to get wrong — a missed detail (an unrailed
rooftop, a scene that needs a street-closure permit, an animal with no
handler noted) becomes a production-day problem, or worse, a safety
incident.

## The Solution

SceneCheck runs a screenplay through a **deterministic, five-agent
pipeline** that extracts structure, assesses risk, researches real-world
production context where it matters, and proposes concrete
recommendations — while keeping a human filmmaker as the final
decision-maker at every single step.

This isn't an AI that writes your film. It's an AI that makes sure nothing
important gets missed before you shoot it.

## 🤝 Human-Centered AI

This is not a chatbot. It's a dashboard built around one architectural
rule, enforced in the data model itself, not just the UI copy:

> **AI detects. AI reasons. AI researches. AI recommends. Human decides.**

Every recommendation in the UI carries a real status
(`PENDING` / `APPROVED` / `MODIFIED` / `REJECTED`), a "Why is this
flagged?" explanation with script evidence and cited sources, and a
readiness score that is explicitly labeled as a transparent heuristic —
never presented as an objective or scientific measurement.

## ✨ Key Features

- 📄 **Screenplay ingestion** — upload `.txt`, `.fountain`, or text-based
  `.pdf`, or use the included demo screenplay
- 🎭 **Full production breakdown per scene** — cast, background actors,
  props, wardrobe, vehicles, animals, makeup/SFX, VFX, equipment, weather,
  stunts, and crowd requirements
- ⚠️ **Risk & complexity scoring** — every scene gets a risk level
  (Low/Medium/High/Critical) and a 1–10 complexity score, backed by both
  LLM reasoning *and* a deterministic safety checklist
- 🔎 **Real external research** — Parallel Search runs for scenes that
  actually need it (permits, safety guidance, location restrictions), with
  every result cited and linked
- ✅ **Human-in-the-loop review** — every recommendation is
  Approve / Modify / Reject / Why, with the original AI suggestion and
  your final decision both preserved
- 📊 **Transparent readiness score** — a formula-based estimate you can
  expand and inspect line by line, not a black box
- 📡 **Live agent progress** — Server-Sent Events stream real backend
  step transitions to the UI, not a fake progress bar
- 📋 **Printable final production plan** — a clean document that
  separates AI analysis from human decisions, section by section
- 🧪 **Actually tested** — 40 backend tests, 9 frontend tests, all passing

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
[`production_research.py`](backend/app/agents/production_research.py).

## 🏗 Architecture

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

Every agent is a separate, typed, single-responsibility module — the
pipeline is **plain Python control flow**
([`orchestrator.py`](backend/app/agents/orchestrator.py)), not a single
prompt asking Gemini to "analyze this screenplay." Structured Gemini
output is validated against Pydantic schemas before anything downstream
trusts it. Live progress streams to the frontend over Server-Sent Events,
one event per real backend step transition.

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| **AI / LLM** | Gemini via [Google Gen AI SDK](https://github.com/googleapis/python-genai) (`google-genai`), Vertex AI runtime |
| **External research** | [Parallel Search API](https://platform.parallel.ai) (`parallel-web` SDK) |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| **Data storage** | Firestore (production data), Cloud Storage (screenplay uploads) — both fall back to local dev stores |
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript 5.7 |
| **Styling** | Tailwind CSS 3, custom design system (glassmorphic bento UI) |
| **Realtime** | Server-Sent Events (native `EventSource`, with polling fallback) |
| **Testing** | pytest + pytest-asyncio (backend), Vitest (frontend) |
| **Deployment** | Docker, Docker Compose, Google Cloud Run |

## 🔗 Parallel Integration

[`ProductionResearchAgent`](backend/app/agents/production_research.py) is
the only place research decisions are made, and
[`parallel_search.py`](backend/app/integrations/parallel_search.py) is the
only place Parallel is called. When a scene trips a deterministic trigger,
it calls the official `parallel-web` SDK's
`client.search(objective=..., search_queries=[...])` against the real
Search API, and every result — title, URL, domain, summary, provider,
timestamp — is persisted per-scene and shown in the UI with a citation
link, both inline on each recommendation's "Why is this flagged?" panel
and in a dedicated "External research" section on every scene.

```json
{"event": "parallel_search", "research_provider": "parallel", "scene_number": 3, "results": 4}
```

If `PARALLEL_API_KEY` is unset, research calls raise a clear error that
the orchestrator turns into a visible "external research unavailable"
state — scene analysis still completes. A dev-only mock mode
(`ALLOW_RESEARCH_MOCK=true`) exists purely so the frontend can be built
without a key; every mock result is tagged `parallel_mock_dev_only` and is
never selected when a real key is present.

## 🎯 Human-Centered Design Principles

| Principle | Where it shows up |
|---|---|
| **Visibility of system status** | Live SSE-driven step list on the analysis page — real backend stage transitions, not a fake timer |
| **Feedback** | Toast confirmations on upload, approve, modify, reject; readiness score recomputes immediately after every decision |
| **User control** | Every recommendation is `PENDING` until a human Approves, Modifies, or Rejects it — nothing enters the final plan automatically |
| **Explainability** | "Why is this flagged?" on every recommendation: script evidence, reasoning, external sources, labeled AI confidence estimate |
| **Error prevention** | A deterministic (non-LLM) checklist scans every scene for stunts-without-a-safety-note, weapons, fire, water, rooftops, child performers, crowds, and missing accessibility info |
| **Recognition over recall** | Scene cards, risk badges, chips, filters — the screenplay becomes scannable structure, not a wall of prose |
| **Human-in-the-loop** | Enforced in the data model: every `Recommendation` carries `status`, `original_recommendation`, and `final_decision` fields that make AI-vs-human explicit everywhere, including the final plan |

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+** (3.9 also works — see note below)
- **Node.js 20+**
- A **Gemini API key** ([aistudio.google.com/apikey](https://aistudio.google.com/apikey)) or a **GCP project** for Vertex AI
- A **[Parallel](https://platform.parallel.ai) API key**

### Quickstart

```bash
git clone https://github.com/maiaPaperTowns/scene-check.git
cd scene-check

cp .env.example backend/.env
cp frontend/.env.example frontend/.env.local
# edit backend/.env: set GEMINI_API_KEY (or GOOGLE_CLOUD_PROJECT) and PARALLEL_API_KEY

make install
make backend    # terminal 1 → http://localhost:8000
make frontend   # terminal 2 → http://localhost:3000
```

Open **http://localhost:3000**, click **Try Demo Screenplay**, and watch
the live agent pipeline run against a real screenplay.

> **Python 3.9 note:** this repo was developed against 3.9 and works there
> with the `eval_type_backport` package (already in `requirements.txt`) to
> support modern `X | None` type hints. 3.11+ is recommended and needs no
> workaround.

### Environment Variables

Full, commented lists live in [`.env.example`](.env.example) (backend) and
[`frontend/.env.example`](frontend/.env.example) (frontend). Summary:

| Variable | Purpose |
|---|---|
| `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `GOOGLE_GENAI_USE_VERTEXAI` | Vertex AI runtime path for Gemini (production default) |
| `GEMINI_API_KEY` | Local-dev alternative to Vertex AI — still calls the real Gemini API |
| `GEMINI_MODEL` | Defaults to `gemini-3.6-flash` |
| `GOOGLE_APPLICATION_CREDENTIALS` | Service-account key for local dev (Cloud Run uses its own identity instead) |
| `GCS_BUCKET` | Cloud Storage bucket for uploaded screenplays (falls back to local disk if unset) |
| `USE_FIRESTORE`, `FIRESTORE_DATABASE` | Enable the Firestore data store (falls back to an in-memory store if unset) |
| `PARALLEL_API_KEY` | Required for real Parallel Search calls |
| `ALLOW_RESEARCH_MOCK` | Dev-only, clearly-labeled mock research when no Parallel key is set — **never `true` in production** |
| `NEXT_PUBLIC_API_URL` | Frontend: URL of the backend API |

### Docker

```bash
docker compose up --build
```

Spins up both services — backend on `:8000`, frontend on `:3000` — reading
the same environment variables from your shell or a root `.env` file.

## 📁 Project Structure

```
scene-check/
├── backend/
│   ├── app/
│   │   ├── agents/            # 5 pipeline agents + deterministic orchestrator
│   │   ├── api/                # FastAPI routes (REST + SSE)
│   │   ├── integrations/      # gemini.py, parallel_search.py, firestore.py, storage.py
│   │   ├── models/             # Pydantic schemas (single source of truth)
│   │   └── services/           # readiness scoring, plan assembly, event bus, store
│   ├── tests/                  # 40 pytest tests
│   └── Dockerfile
├── frontend/
│   ├── app/                    # Next.js App Router pages
│   ├── components/
│   │   ├── scenecheck/        # domain components (scene cards, readiness gauge, ...)
│   │   └── ui/                 # design-system primitives (Button, Badge, Modal, Toast)
│   ├── lib/                    # api client, types, hooks, utils (+ vitest tests)
│   └── Dockerfile
├── samples/
│   └── demo_screenplay.fountain
├── scripts/
│   └── smoke_test.sh           # end-to-end API smoke test
├── docs/                       # deployment, demo script, hackathon compliance docs
├── docker-compose.yml
├── Makefile
└── LICENSE
```

~2,900 lines of backend Python, ~2,800 lines of frontend TypeScript/TSX.

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service + integration config status |
| `POST` | `/api/productions` | Create a production |
| `POST` | `/api/productions/{id}/screenplay` | Upload a screenplay file |
| `POST` | `/api/productions/{id}/screenplay/demo` | Load the bundled demo screenplay |
| `POST` | `/api/productions/{id}/analyze` | Start the agent pipeline |
| `GET` | `/api/productions/{id}/analysis-status` | Poll analysis status |
| `GET` | `/api/productions/{id}/events` | SSE stream of live agent progress |
| `GET` | `/api/productions/{id}` | Full production detail (summary + scenes + readiness) |
| `GET` | `/api/productions/{id}/scenes` | All scenes for a production |
| `GET` | `/api/productions/{id}/scenes/{scene_id}` | Single scene detail |
| `PATCH` | `/api/productions/{id}/recommendations/{rec_id}` | Approve / Modify / Reject a recommendation |
| `GET` | `/api/productions/{id}/plan` | Final production plan |

Interactive OpenAPI docs are available at `/docs` when the backend is
running.

## 🧪 Testing

```bash
# Backend — schema validation, readiness scoring, risk checklist,
# research triggers, recommendation state transitions, API (40 tests)
cd backend && source .venv/bin/activate && python -m pytest tests/ -q

# Frontend — filter/search logic and utility unit tests (9 tests)
cd frontend && npx vitest run

# End-to-end smoke test against a running backend
./scripts/smoke_test.sh
```

## 🎥 Demo

The bundled demo screenplay,
[`samples/demo_screenplay.fountain`](samples/demo_screenplay.fountain)
("The Last Delivery"), is a 5-scene short-film script written to trigger a
night traffic scene, a critical-risk unrailed rooftop, a mobility-aid-heavy
crowd scene, and a public-riverfront permit trigger — so a single
**Try Demo Screenplay** run exercises the full range of what SceneCheck
catches.

A minute-by-minute walkthrough for a live demo is in
[`docs/DEMO_SCRIPT_3_MINUTES.md`](docs/DEMO_SCRIPT_3_MINUTES.md).

## ☁️ Deployment

Full Cloud Run + Vertex AI + Firestore + Cloud Storage walkthrough with
copy-pasteable `gcloud` commands:
**[`docs/DEPLOY_GOOGLE_CLOUD.md`](docs/DEPLOY_GOOGLE_CLOUD.md)**

## 📚 Hackathon Documentation

| Document | Purpose |
|---|---|
| [`docs/HACKATHON_REQUIREMENTS.md`](docs/HACKATHON_REQUIREMENTS.md) | Honestly-graded requirement-by-requirement compliance matrix |
| [`docs/FINAL_AUDIT.md`](docs/FINAL_AUDIT.md) | Itemized functional audit checklist |
| [`docs/DEVPOST_SUBMISSION.md`](docs/DEVPOST_SUBMISSION.md) | Devpost submission draft |
| [`docs/DEMO_SCRIPT_3_MINUTES.md`](docs/DEMO_SCRIPT_3_MINUTES.md) | Scripted live-demo walkthrough |
| [`docs/USER_TESTING.md`](docs/USER_TESTING.md) | Usability testing protocol |
| [`docs/DEPLOY_GOOGLE_CLOUD.md`](docs/DEPLOY_GOOGLE_CLOUD.md) | Production deployment guide |

## 🗺 Roadmap

- [ ] Multi-user review (decisions are currently single-session)
- [ ] Scheduling view grouping scenes by shared location/cast to suggest a shoot order
- [ ] Budget-tier cost estimation using the existing breakdown data
- [ ] Screen-reader accessibility audit

## 🤝 Contributing

Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) for
local setup, ground rules (the human-in-the-loop guarantee is
non-negotiable), and the pre-PR checklist.

## 📄 License

Released under the **[MIT License](LICENSE)** — see [`LICENSE`](LICENSE)
for the full text.

---

<div align="center">

Built with Gemini, Vertex AI, and Parallel for **Agentic Cinema: The
Blockbuster Hackathon**.

</div>
