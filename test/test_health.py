import pytest
from app.config import get_settings , Settings
from app.main import app, get_answerer, StubAnswerer
import asyncio



class FakeAnswerer:
    async def answer(self, question: str) -> str:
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

def test_ask_stream(client):
    r = client.post("/ask/stream", json={"question": "hello there"})

    assert r.status_code == 200
    assert "text/event-stream" in r.headers["content-type"]

    events = [e for e in r.text.split("\n\n") if e]
    assert events == [
        "data: You",
        "data: asked:",
        "data: hello",
        "data: there",
        "data: [DONE]",
    ]


def test_ask_stream_wrong_key(client):
    r = client.post(
        "/ask/stream",
        json={"question": "hi"},
        headers={"X-API-Key": "wrong"},
    )
    assert r.status_code == 401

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


class SlowAnswerer:
    async def answer(self, question: str) -> str:
        await asyncio.sleep(1)      # longer than the 0.1 s timeout below
        return "too late"


def slow_get_answerer():
    return SlowAnswerer()


def tiny_timeout_settings():
    return Settings(
        api_key=get_settings().api_key,   # same key conftest.py sends
        answer_timeout_seconds=0.1,
    )


@pytest.fixture
def use_slow_answerer_and_tiny_timeout():
    app.dependency_overrides[get_answerer] = slow_get_answerer
    app.dependency_overrides[get_settings] = tiny_timeout_settings
    yield
    app.dependency_overrides.clear()


def test_ask_timeout_returns_504(client, use_slow_answerer_and_tiny_timeout):
    r = client.post("/ask", json={"question": "hi"})
    assert r.status_code == 504
    assert "too long" in r.json()["detail"]




