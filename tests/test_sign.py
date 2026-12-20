import pytest

from app.api.services import sign_logic, sign_model

FRAME = [0.0] * 201
URL = "/sign/recognize"


def body():
    return {"frames": [FRAME] * 3, "fps": 30}


def say(monkeypatch, word, confidence=0.9):
    monkeypatch.setattr(sign_model, "predict", lambda frames, fps: (word, confidence))


@pytest.fixture(autouse=True)
def fresh_state():
    sign_logic._state["pending"].clear()
    sign_logic._state["last"] = 0.0


def test_single_word_answers(client, monkeypatch):
    say(monkeypatch, "INTERNET")
    data = client.post(URL, json=body()).json()
    assert data["status"] == "answered"
    assert data["word"] == "INTERNET"
    assert data["gloss"] == ["INTERNET"]
    assert data["ticket"] is None
    assert data["message"] is None


def test_two_words_wait_then_answer(client, monkeypatch):
    say(monkeypatch, "BREAKFAST")
    assert client.post(URL, json=body()).json()["status"] == "waiting"
    say(monkeypatch, "TIME")
    data = client.post(URL, json=body()).json()
    assert data["status"] == "answered"
    assert data["gloss"] == ["BREAKFAST", "TIME"]


def test_doctor_opens_emergency_ticket(client, monkeypatch):
    say(monkeypatch, "DOCTOR")
    data = client.post(URL, json=body()).json()
    assert data["emergency"] is True
    assert data["ticket"]["dept"] == "medical"
    assert data["ticket"]["priority"] == "قصوى"
    assert data["ticket"]["id"].startswith("NP-")


def test_unknown_pair_gives_error(client, monkeypatch):
    say(monkeypatch, "ROOM")
    assert client.post(URL, json=body()).json()["status"] == "waiting"
    say(monkeypatch, "BREAKFAST")
    data = client.post(URL, json=body()).json()
    assert data["status"] == "error"
    assert data["message"]


def test_bad_frames_are_rejected(client):
    assert client.post(URL, json={"frames": [[1, 2, 3]], "fps": 30}).status_code == 422
    assert client.post(URL, json={"frames": [], "fps": 30}).status_code == 422


def test_response_has_contract_fields(client, monkeypatch):
    say(monkeypatch, "INTERNET")
    data = client.post(URL, json=body()).json()
    assert set(data) == {"status", "word", "confidence", "question", "reply",
                         "gloss", "ticket", "emergency", "message"}