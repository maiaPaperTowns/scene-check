#!/usr/bin/env bash
# Integration smoke test for SceneCheck's backend API.
#
# Verifies: health check -> create production -> load demo screenplay ->
# (optionally) run analysis if Gemini/Parallel credentials are configured ->
# fetch scenes/plan.
#
# Usage:
#   ./scripts/smoke_test.sh [API_BASE]
# Defaults to http://localhost:8000. Requires the backend to already be
# running (e.g. `make backend` or `docker compose up backend`).

set -euo pipefail

API_BASE="${1:-http://localhost:8000}"
PASS=0
FAIL=0

check() {
  local description="$1"
  local status="$2"
  if [ "$status" -eq 0 ]; then
    echo "  [PASS] $description"
    PASS=$((PASS + 1))
  else
    echo "  [FAIL] $description"
    FAIL=$((FAIL + 1))
  fi
}

echo "SceneCheck smoke test -- API base: $API_BASE"
echo

echo "1. Health check"
HEALTH=$(curl -sf "$API_BASE/api/health") && check "GET /api/health" 0 || check "GET /api/health" 1
echo "   $HEALTH"
GEMINI_OK=$(echo "$HEALTH" | python3 -c "import json,sys; print(json.load(sys.stdin)['gemini_configured'])" 2>/dev/null || echo "false")
PARALLEL_OK=$(echo "$HEALTH" | python3 -c "import json,sys; print(json.load(sys.stdin)['parallel_configured'])" 2>/dev/null || echo "false")

echo
echo "2. Create production"
CREATE=$(curl -sf -X POST "$API_BASE/api/productions" \
  -H "Content-Type: application/json" \
  -d '{"title":"Smoke Test Production","city":"Chicago","production_type":"Short Film"}') \
  && check "POST /api/productions" 0 || check "POST /api/productions" 1
PID=$(echo "$CREATE" | python3 -c "import json,sys; print(json.load(sys.stdin)['id'])")
echo "   production_id=$PID"

echo
echo "3. Load demo screenplay"
curl -sf -X POST "$API_BASE/api/productions/$PID/screenplay/demo" > /dev/null \
  && check "POST /api/productions/{id}/screenplay/demo" 0 \
  || check "POST /api/productions/{id}/screenplay/demo" 1

echo
if [ "$GEMINI_OK" = "True" ] && [ "$PARALLEL_OK" = "True" ]; then
  echo "4. Run analysis (Gemini + Parallel configured)"
  curl -sf -X POST "$API_BASE/api/productions/$PID/analyze" > /dev/null \
    && check "POST /api/productions/{id}/analyze" 0 \
    || check "POST /api/productions/{id}/analyze" 1

  echo "   waiting for analysis to complete (up to 90s)..."
  STATUS="RUNNING"
  for i in $(seq 1 30); do
    sleep 3
    STATUS=$(curl -sf "$API_BASE/api/productions/$PID/analysis-status" \
      | python3 -c "import json,sys; print(json.load(sys.stdin)['analysis_status'])")
    [ "$STATUS" != "RUNNING" ] && [ "$STATUS" != "NOT_STARTED" ] && break
  done
  echo "   final status: $STATUS"
  check "Analysis reaches a terminal state" $([ "$STATUS" = "COMPLETED" ] || [ "$STATUS" = "FAILED" ] && echo 0 || echo 1)

  if [ "$STATUS" = "COMPLETED" ]; then
    echo
    echo "5. Fetch scenes and plan"
    curl -sf "$API_BASE/api/productions/$PID/scenes" > /dev/null \
      && check "GET /api/productions/{id}/scenes" 0 || check "GET /api/productions/{id}/scenes" 1
    curl -sf "$API_BASE/api/productions/$PID/plan" > /dev/null \
      && check "GET /api/productions/{id}/plan" 0 || check "GET /api/productions/{id}/plan" 1
  else
    echo "   Skipping scene/plan checks -- analysis did not complete (check credentials)."
  fi
else
  echo "4-5. Skipping live analysis -- GEMINI/PARALLEL credentials not configured on the server."
  echo "     (This is expected in CI / unconfigured local dev. Set GOOGLE_CLOUD_PROJECT +"
  echo "     PARALLEL_API_KEY on the backend to exercise the full pipeline.)"
fi

echo
echo "-----------------------------------"
echo "Passed: $PASS  Failed: $FAIL"
if [ "$FAIL" -gt 0 ]; then
  exit 1
fi
