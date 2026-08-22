# Contributing to SceneCheck

Thanks for considering a contribution. This started as a hackathon project,
so the bar for "good enough to merge" is: it works, it's tested, and it
doesn't quietly break the human-in-the-loop guarantees the product is built
around.

## Getting set up

See [README.md](README.md#run-locally) for local dev setup.

## Ground rules

- **Never let an AI recommendation silently become a decision.** Every new
  recommendation-producing feature must land in `PENDING` status and require
  an explicit Approve/Modify/Reject from a human before it affects the
  readiness score or the final plan.
- **Validate structured model output.** If you add a new Gemini call, use
  `generate_structured()` (`backend/app/integrations/gemini.py`) so the
  response is validated against a Pydantic schema, not trusted as raw text.
- **Keep the orchestrator deterministic.** Control flow (which agent runs
  next, whether research is triggered) belongs in plain Python in
  `orchestrator.py` / `production_research.py`, not inside a prompt.
- **Don't fake progress.** If you add a new pipeline stage, it should
  correspond to real backend work with a real start/end, not a timer.

## Before opening a PR

```bash
# Backend
cd backend && source .venv/bin/activate
python -m pytest tests/ -q

# Frontend
cd frontend
npm run build
npx vitest run
```

## Reporting issues

Open a GitHub issue with steps to reproduce. If it's a Gemini/Parallel
integration issue, include the structured log line from the backend
(`{"event": "agent_step", ...}`) if you have it -- it has the failing step,
provider, and duration, and never contains screenplay text or secrets.
