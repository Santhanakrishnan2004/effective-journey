import pytest
from app.config import settings
from app.main import app, get_answerer, StubAnswerer


import pytest
from app.main import app, get_answerer


class FakeAnswerer:
    def answer(self, question: str) -> str:
        return "fake answer"


def fake_get_answerer():
    return FakeAnswerer()


@pytest.fixture
def use_fake_answerer():
    app.dependency_overrides[get_answerer] = fake_get_answerer
    yield
    app.dependency_overrides.clear()


def test_ask_with_fake(client, use_fake_answerer):
    r = client.post("/ask", json={"question": "Majjava"})
    assert r.status_code == 200
    assert r.json() == {"answer": "fake answer", "question_length": 7}

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"



def test_ask(client):
    r = client.post("/ask", json={"question": "Majjava"})
    assert r.status_code == 200
    assert r.json() == {"answer": "You asked: Majjava", "question_length": 7}


@pytest.mark.parametrize(
    "body",
    [
        {"question": ""},
        {"question": "a" * 501},
        {},
        {"question": 123},
    ],
    ids=["empty", "too_long", "missing", "not_a_string"],
)
def test_ask_bad_input(client, body):
    r = client.post("/ask", json=body)
    assert r.status_code == 422


def test_ask_no_key(client):
    r = client.post("/ask", json={"question": "hi"}, headers={"X-API-Key": ""})
    assert r.status_code == 401


def test_ask_wrong_key(client):
    r = client.post("/ask", json={"question": "hi"}, headers={"X-API-Key": "wrong"})
    assert r.status_code == 401





