from fastapi.testclient import TestClient

from enterprise_qa.web.app import create_app


def test_web_health():
    client = TestClient(create_app())
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["as_of_date"] == "2026-03-27"


def test_web_ask():
    client = TestClient(create_app())
    res = client.post("/api/ask", json={"question": "张三的部门是什么？"})
    assert res.status_code == 200
    data = res.json()
    assert "研发部" in data["text"]
    assert len(data["sources"]) >= 1


def test_web_index():
    client = TestClient(create_app())
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
