"""What get_secret() promises: few reads, fresh values, and no outage of our own."""

import pytest

from app import secret_store


class FakeSecretManager:
    """Answers each read with the next value of a list; an exception is raised."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.reads = 0

    def get_secret(self, resource: str) -> str:
        assert resource == "projects/test-project/secrets/s/versions/latest"
        answer = self.answers[min(self.reads, len(self.answers) - 1)]
        self.reads += 1
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def clock(monkeypatch):
    """A clock the test moves by hand, and an empty memory."""
    now = [1000.0]
    monkeypatch.setattr(secret_store.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(secret_store, "_memory", {})
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "test-project")
    monkeypatch.delenv("VAULT_ADDR", raising=False)
    return now


def use(monkeypatch, *answers) -> FakeSecretManager:
    fake = FakeSecretManager(*answers)
    monkeypatch.setattr(secret_store, "_client", fake)
    return fake


def test_reads_once_in_five_minutes(clock, monkeypatch):
    fake = use(monkeypatch, "v1")
    assert secret_store.get_secret("s") == "v1"
    clock[0] += secret_store.MAX_AGE_SECONDS - 1
    assert secret_store.get_secret("s") == "v1"
    assert fake.reads == 1


def test_uses_a_new_version_after_five_minutes(clock, monkeypatch, caplog):
    use(monkeypatch, "v1", "v2")
    assert secret_store.get_secret("s") == "v1"
    clock[0] += secret_store.MAX_AGE_SECONDS
    assert secret_store.get_secret("s") == "v2"
    assert "secret s: now serving a new version (" in caplog.text
    assert "v2" not in caplog.text


def test_keeps_the_last_value_when_a_read_fails(clock, monkeypatch):
    use(monkeypatch, "v1", RuntimeError("store down"), "v2")
    assert secret_store.get_secret("s") == "v1"
    clock[0] += secret_store.MAX_AGE_SECONDS
    assert secret_store.get_secret("s") == "v1"
    clock[0] += secret_store.RETRY_SECONDS
    assert secret_store.get_secret("s") == "v2"


def test_raises_when_the_first_read_fails(clock, monkeypatch):
    use(monkeypatch, RuntimeError("permission denied"))
    with pytest.raises(RuntimeError):
        secret_store.get_secret("s")


def test_reads_vault_when_its_address_is_set(clock, monkeypatch):
    monkeypatch.setenv("VAULT_ADDR", "https://vault.example.com")
    monkeypatch.setattr(secret_store.vault_client, "read", lambda name: f"vault:{name}")
    assert secret_store.get_secret("s") == "vault:s"
