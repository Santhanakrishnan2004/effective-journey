from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_ask():
    r=client.post("/ask",json={"question": "Majjava"})
    assert r.status_code == 200
    assert r.json() == {"answer": "You asked: Majjava", "question_length": 7}

def test_ask_failed():
    r=client.post("/ask",json={"question": ""})
    assert r.status_code == 422
    assert r.json() == {
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "question"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
