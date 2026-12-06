import sys
sys.path.insert(0, "src")
from extractor import extract


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    def __init__(self, text, error):
        self.text = text
        self.error = error
        self.calls = 0

    def generate_content(self, **kwargs):
        self.calls += 1
        if self.error:
            raise self.error
        return FakeResponse(self.text)


class FakeClient:
    def __init__(self, text=None, error=None):
        self.models = FakeModels(text, error)


def test_good_answer():
    client = FakeClient(text='{"merchant":"City Store","date":null,"total":850,"currency":"PKR"}')
    result = extract("City Store | Total PKR 850", client, "fake")
    assert result["error"] is None
    assert result["data"]["total"] == 850


def test_blank_input_does_not_call_model():
    client = FakeClient(text="should not be used")
    result = extract("   ", client, "fake")
    assert result["data"]["merchant"] is None
    assert client.models.calls == 0


def test_timeout():
    client = FakeClient(error=TimeoutError("timed out"))
    result = extract("City Store | Total PKR 850", client, "fake")
    assert result["data"] is None
    assert "api error" in result["error"]


def test_empty_response():
    client = FakeClient(text="")
    result = extract("City Store | Total PKR 850", client, "fake")
    assert "empty or refused" in result["error"]


def test_bad_json():
    client = FakeClient(text="this is not json")
    result = extract("City Store | Total PKR 850", client, "fake")
    assert "invalid data" in result["error"]


def test_negative_total_rejected():
    client = FakeClient(text='{"merchant":"X","date":null,"total":-5,"currency":"PKR"}')
    result = extract("X total -5", client, "fake")
    assert result["data"] is None
    assert "invalid data" in result["error"]


def test_busy_server_retries_then_gives_up():
    client = FakeClient(error=Exception("503 UNAVAILABLE"))
    result = extract("City Store | Total PKR 850", client, "fake", retries=2, wait=0)
    assert client.models.calls == 2
    assert "api error" in result["error"]
