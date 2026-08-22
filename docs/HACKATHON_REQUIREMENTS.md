# Hackathon Compliance Matrix -- Agentic Cinema: The Blockbuster Hackathon (Parallel track)

Status legend:

- **IMPLEMENTED** -- exists in this repository and runs at the described point.
- **NEEDS CONFIGURATION** -- code is implemented and will run for real once you supply credentials (a GCP project, a Parallel API key, etc.) -- it is not a stub.
- **HUMAN ACTION REQUIRED** -- something only a person can do outside this repo (make it public, upload a video, fill a form).
- **NOT COMPLETE** -- not implemented.

This file is kept honest on purpose: nothing below is marked complete unless it is genuinely implemented or genuinely just waiting on your credentials/actions.

| Requirement | SceneCheck implementation | Repository evidence | Status |
|---|---|---|---|
| Functional AI agent / multi-agent workflow | 5 typed agent modules (`ScriptParserAgent`, `ProductionBreakdownAgent`, `RiskAndConstraintAgent`, `ProductionResearchAgent`, `RecommendationAgent`) orchestrated by a deterministic state machine | [`backend/app/agents/`](../backend/app/agents/), [`orchestrator.py`](../backend/app/agents/orchestrator.py) | IMPLEMENTED |
| Uses Gemini | Every content-generating agent calls Gemini via the Google Gen AI SDK (`google-genai`) with structured JSON output validated against Pydantic schemas | [`backend/app/integrations/gemini.py`](../backend/app/integrations/gemini.py) | NEEDS CONFIGURATION (set `GOOGLE_CLOUD_PROJECT` or `GEMINI_API_KEY`) |
| Google Cloud agent technology / Google Cloud at runtime | Gemini runs through **Vertex AI** by default (`GOOGLE_GENAI_USE_VERTEXAI=true` + `GOOGLE_CLOUD_PROJECT`), Cloud Storage stores uploaded screenplays, Firestore is the production data store, Cloud Run is the deployment target | [`backend/app/integrations/{gemini,storage,firestore}.py`](../backend/app/integrations/), [`docs/DEPLOY_GOOGLE_CLOUD.md`](DEPLOY_GOOGLE_CLOUD.md) | NEEDS CONFIGURATION |
| Google ADK (`google-adk`) specifically | Not used. SceneCheck uses a hand-rolled deterministic orchestrator instead of the ADK agent/runner framework -- a deliberate choice: the hackathon brief explicitly asks for a *visible, deterministic* step sequence rather than an opaque agent loop, and the orchestrator in `orchestrator.py` makes every transition auditable as plain Python. Vertex AI (via `google-genai`) is the Google Cloud agent runtime actually used. | -- | NOT COMPLETE (by design; see note above) |
| Parallel Search API at runtime | `ProductionResearchAgent` calls the official `parallel-web` SDK's `client.search(...)` for scenes that trip deterministic triggers (HIGH/CRITICAL risk, a specified production city, or location/element keywords -- streets, parks, transit, rooftops, water, fire, weapons, animals, drones, vehicles, crowds). Results (title/url/domain/summary/provider/timestamp) are persisted and shown in the UI with citations. | [`backend/app/integrations/parallel_search.py`](../backend/app/integrations/parallel_search.py), [`backend/app/agents/production_research.py`](../backend/app/agents/production_research.py) | NEEDS CONFIGURATION (set `PARALLEL_API_KEY`) |
| Deterministic multi-step agent workflow | `orchestrator.py` runs 8 explicit, sequential, typed stages (`reading_screenplay` -> `segmenting_scenes` -> `extracting_elements` -> `checking_complexity` -> `researching_constraints` -> `identifying_safety` -> `generating_recommendations` -> `building_dashboard`), each persisted as an `AgentStep` and streamed live to the UI over SSE. Research triggering is plain Python (`should_research_scene`), not a model decision. | [`backend/app/agents/orchestrator.py`](../backend/app/agents/orchestrator.py) | IMPLEMENTED |
| Solves a real media & entertainment workflow | Converts a screenplay into a production breakdown, risk assessment, and human-reviewed production plan -- the actual pre-production coordination work an AD/producer does by hand | Whole repo; see [README](../README.md#the-problem) | IMPLEMENTED |
| Complete full-stack product | FastAPI backend + Next.js/TypeScript/Tailwind frontend, persistent data model, file upload, live progress UI, dashboard, scene detail, human review flows, printable final plan | [`backend/`](../backend/), [`frontend/`](../frontend/) | IMPLEMENTED |
| Hostable at a public URL | Dockerfiles for both services, `docker-compose.yml`, and a Cloud Run deployment guide are all in the repo | [`docker-compose.yml`](../docker-compose.yml), [`docs/DEPLOY_GOOGLE_CLOUD.md`](DEPLOY_GOOGLE_CLOUD.md) | NEEDS CONFIGURATION (you must actually deploy it) |
| Public open-source repository | This repository, with a LICENSE and full source | -- | HUMAN ACTION REQUIRED (make the repo public) |
| Open-source LICENSE | MIT | [`LICENSE`](../LICENSE) | IMPLEMENTED |
| Setup and execution instructions | Full local-dev, Docker, and Cloud Run instructions | [`README.md`](../README.md#run-locally) | IMPLEMENTED |
| Google Cloud and Parallel integration visible in source code | Dedicated, single-responsibility integration modules for both, with structured logging (`research_provider: "parallel"`, `agent_step`, `duration_ms`, etc.) at every call site | [`backend/app/integrations/`](../backend/app/integrations/), [`backend/app/logging_config.py`](../backend/app/logging_config.py) | IMPLEMENTED |
| No OpenAI/Anthropic/Claude runtime API | The application backend never imports or calls any non-Google model API. Claude Code was used as the development tool to write this code, per the hackathon's own allowance -- it is not called by the running application. | `backend/requirements.txt` has no `openai`/`anthropic` dependency | IMPLEMENTED |
| Usable in a 3-minute live demo | Demo screenplay + scripted walkthrough | [`samples/demo_screenplay.fountain`](../samples/demo_screenplay.fountain), [`docs/DEMO_SCRIPT_3_MINUTES.md`](DEMO_SCRIPT_3_MINUTES.md) | IMPLEMENTED |
| English demo / subtitles requirement | The included demo screenplay and UI are in English | -- | HUMAN ACTION REQUIRED (record the demo video in English / add subtitles) |
| Devpost description | Full draft ready to paste in | [`docs/DEVPOST_SUBMISSION.md`](DEVPOST_SUBMISSION.md) | HUMAN ACTION REQUIRED (paste into Devpost, add real links) |
| Partner track selected: Parallel | Draft submission explicitly targets the Parallel track | [`docs/DEVPOST_SUBMISSION.md`](DEVPOST_SUBMISSION.md) | HUMAN ACTION REQUIRED (select it in the Devpost form) |
| Hosted production deployment verified | -- | -- | HUMAN ACTION REQUIRED |
| Public project URL added to Devpost | -- | -- | HUMAN ACTION REQUIRED |
| Public GitHub URL added to Devpost | -- | -- | HUMAN ACTION REQUIRED |
| 3-minute demo video uploaded (YouTube/Vimeo, public) | -- | -- | HUMAN ACTION REQUIRED |
| All eligible team members added on Devpost | -- | -- | HUMAN ACTION REQUIRED |
| Repository license detected by hosting platform | Standard `LICENSE` file at repo root (GitHub/GitLab auto-detect this) | [`LICENSE`](../LICENSE) | IMPLEMENTED (detection itself happens once pushed/public) |

See [`docs/FINAL_AUDIT.md`](FINAL_AUDIT.md) for the itemized functional checklist this matrix summarizes.
