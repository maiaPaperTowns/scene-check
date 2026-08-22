# Devpost Submission Draft -- SceneCheck

Copy/paste into the Devpost form. Fill in the `[ADD ...]` placeholders --
nothing here invents a URL or a result that doesn't exist yet.

## Project Name

SceneCheck

## Tagline

Human-centered agentic pre-production for filmmakers -- AI recommends, you decide.

## Inspiration

Most "AI for film" tools point at the wrong problem: they try to replace the
creative work -- write the scene, generate the shot, cut the trailer. But the
thing that actually burns hours in pre-production isn't creative, it's
clerical: reading a screenplay scene by scene and manually pulling out every
character, prop, location, safety concern, and scheduling constraint, then
researching what's actually required to shoot it. A single missed detail --
a rooftop with no railing, a scene that needs a street-closure permit, a
child performer with no guardian noted -- turns into a production-day
problem. We wanted an agent that does that unglamorous extraction and
research work, and then gets out of the way so the human production team can
make the actual decisions.

## What it does

Upload a screenplay (or use the included demo) and SceneCheck runs it
through a five-agent pipeline: it parses scene structure, extracts a full
production breakdown (cast, props, wardrobe, vehicles, animals, equipment,
weather, stunts), assesses risk and complexity per scene, runs real external
research via Parallel Search for scenes that need it (permits, safety
guidance, location restrictions), and synthesizes concrete recommendations.
Every recommendation is Approve / Modify / Reject / Why -- nothing enters the
production plan without an explicit human decision. The dashboard shows a
transparent "readiness estimate," scene-by-scene risk cards, and a final
production plan that clearly separates AI analysis from human decisions.

## How we built it

Backend: FastAPI + Pydantic, with a deterministic orchestrator
(`backend/app/agents/orchestrator.py`) that runs eight explicit stages and
streams live progress to the frontend over Server-Sent Events. Each agent is
a typed, single-responsibility Python module -- there is no single
mega-prompt asking Gemini to "analyze this screenplay." Structured Gemini
output is validated against Pydantic schemas before anything downstream
trusts it. Frontend: Next.js (App Router) + TypeScript + Tailwind, hand-built
UI (no chatbot -- scene cards, risk badges, a live agent-progress list, and
review flows with modals and toasts).

## Google Cloud / Gemini usage

Gemini runs through the Google Gen AI SDK against **Vertex AI**
(`GOOGLE_GENAI_USE_VERTEXAI=true` + a GCP project), which is the deployed
runtime path. All four content-generating agent calls
(`ScriptParserAgent`, `ProductionBreakdownAgent`, `RiskAndConstraintAgent`,
`RecommendationAgent`) request structured JSON output constrained to a
Pydantic schema, and the response is re-validated in Python before it's ever
persisted or shown to the user. Uploaded screenplays are stored in Cloud
Storage; production/scene/recommendation data lives in Firestore; the
backend deploys to Cloud Run. See `backend/app/integrations/gemini.py` and
`docs/DEPLOY_GOOGLE_CLOUD.md`.

## Parallel usage

`ProductionResearchAgent` (`backend/app/agents/production_research.py`) is
the required Parallel integration. It does **not** search for every scene --
a deterministic trigger function decides when external context is actually
useful (HIGH/CRITICAL risk scenes, a production city being specified, or
scene content matching location/element keywords like streets, parks,
rooftops, water, weapons, animals, or crowds). When triggered, it calls the
official `parallel-web` SDK's `client.search(...)` with a natural-language
objective and 2-5 keyword queries, and the results (title, URL, domain,
summary) are stored per-scene and shown to the user with clickable citations
-- both inline on each recommendation's "Why is this flagged?" panel and in
a dedicated "External research" section on every scene.

## Human-centered design

We treated the "AI recommends, you decide" line as a hard interaction
constraint, not a tagline:

- **Visibility of system status:** the analysis page shows real backend
  step transitions over SSE (`reading_screenplay` -> ... ->
  `building_dashboard`), not a fake progress bar.
- **User control:** every recommendation carries an explicit
  PENDING/APPROVED/MODIFIED/REJECTED state; Modify preserves both the
  original AI suggestion and the human's edited decision.
- **Explainability:** every recommendation has a "Why is this flagged?"
  panel with the exact script evidence quoted, the reasoning, external
  sources (if any), and a labeled "AI confidence estimate."
- **Error prevention:** a deterministic (non-LLM) checklist scans every
  scene for stunts-without-a-safety-plan, weapons, fire, water, rooftops,
  child performers, crowds, and missing accessibility notes, so these can
  never be silently missed by a single model call.
- **Recognition over recall:** scene cards, risk badges, and chips turn the
  screenplay into scannable structure instead of a wall of prose.

## Challenges

Keeping the pipeline genuinely deterministic while still using an LLM for
the parts that need language understanding -- we drew the line at "Gemini
extracts and reasons about content, plain Python decides control flow and
research triggers," which meant writing (and testing) the trigger logic and
the safety checklist as ordinary code rather than folding them into a
prompt. Getting Pydantic v2's structured-output validation to reliably round
trip through Gemini's JSON mode also took a retry-with-stricter-prompt
fallback (`generate_structured` in `gemini.py`).

## Accomplishments

A complete, working, human-in-the-loop pipeline end to end -- upload to
final plan -- with every Approve/Modify/Reject/Why interaction actually
wired to real backend state, a readiness score that recomputes immediately
after each decision, and real Parallel citations in the UI.

## What we learned

That the interesting design problem in "agentic" products for professional
workflows isn't the agent loop, it's the seams -- where does the model's
judgment stop and the human's authority start, and how do you make that seam
visible instead of papering over it with a chat interface.

## What's next

Multi-user review (right now decisions are single-session), a scheduling
view that groups scenes by shared location/cast to suggest a shoot order,
and budget-tier cost estimation using the same breakdown data.

## Technologies used

Python, FastAPI, Pydantic, Google Gen AI SDK (Vertex AI / Gemini), Google
Cloud Storage, Firestore, Cloud Run, Parallel Search API, Next.js, React,
TypeScript, Tailwind CSS, Server-Sent Events.

## Links

- Hosted project: [ADD URL]
- GitHub: [ADD URL]
- Demo video: [ADD URL]
