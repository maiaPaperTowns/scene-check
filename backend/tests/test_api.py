from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "gemini_configured" in body
    assert "parallel_configured" in body


def test_create_production():
    resp = client.post(
        "/api/productions",
        json={"title": "My Short Film", "city": "Austin", "production_type": "Short Film"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["title"] == "My Short Film"
    assert body["analysis_status"] == "NOT_STARTED"
    assert body["id"]


def test_create_production_requires_title():
    resp = client.post("/api/productions", json={"city": "Austin"})
    assert resp.status_code == 422


def test_get_unknown_production_404():
    resp = client.get("/api/productions/does-not-exist")
    assert resp.status_code == 404


def test_upload_unsupported_file_type_rejected():
    create = client.post("/api/productions", json={"title": "T"})
    pid = create.json()["id"]
    resp = client.post(
        f"/api/productions/{pid}/screenplay",
        files={"file": ("script.docx", b"not a real docx", "application/octet-stream")},
    )
    assert resp.status_code == 415


def test_use_demo_screenplay():
    create = client.post("/api/productions", json={"title": "Demo Test"})
    pid = create.json()["id"]
    resp = client.post(f"/api/productions/{pid}/screenplay/demo")
    assert resp.status_code == 200
    body = resp.json()
    assert body["is_demo"] is True
    assert body["screenplay_text"]
    assert "THE LAST DELIVERY" in body["screenplay_text"] or len(body["screenplay_text"]) > 500


def test_analyze_requires_screenplay_first():
    create = client.post("/api/productions", json={"title": "No Screenplay Yet"})
    pid = create.json()["id"]
    resp = client.post(f"/api/productions/{pid}/analyze")
    assert resp.status_code == 400


def test_plan_unavailable_before_analysis_completes():
    create = client.post("/api/productions", json={"title": "Plan Test"})
    pid = create.json()["id"]
    resp = client.get(f"/api/productions/{pid}/plan")
    assert resp.status_code == 409


def test_patch_unknown_recommendation_404():
    create = client.post("/api/productions", json={"title": "Rec Test"})
    pid = create.json()["id"]
    resp = client.patch(
        f"/api/productions/{pid}/recommendations/does-not-exist",
        json={"status": "APPROVED"},
    )
    assert resp.status_code == 404
