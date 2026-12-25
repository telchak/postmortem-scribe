"""Where the agent gets its credentials: every tool that needs one calls get_secret().

A value is kept in memory for five minutes, then read again. When a secret gets a
new version, the running agent therefore uses it within five minutes.
"""

import hashlib
import logging
import os
import time

from google.adk.integrations.secret_manager import SecretManagerClient

from app import vault_client

log = logging.getLogger("secret_store")

MAX_AGE_SECONDS = 300  # read a secret again after five minutes
RETRY_SECONDS = 30  # if that read fails, try again after this long

_client = None
_memory = {}  # name of the secret -> (time of the next read, value)


def get_secret(name: str) -> str:
    """Return the credential called `name`, from memory if it was read recently."""
    now = time.monotonic()
    next_read, value = _memory.get(name, (0, None))
    if now < next_read:
        return value
    try:
        new_value = _read(name)
    except Exception as exc:
        if value is None:
            raise  # never read before: there is no value to fall back on
        log.warning("secret %s: read failed, keeping the last value: %s", name, exc)
        _memory[name] = (now + RETRY_SECONDS, value)
        return value
    if value is not None and new_value != value:
        fingerprint = hashlib.sha256(new_value.encode()).hexdigest()[:8]
        log.warning("secret %s: now serving a new version (%s)", name, fingerprint)
    _memory[name] = (now + MAX_AGE_SECONDS, new_value)
    return new_value


def _read(name: str) -> str:
    """Read a secret from Vault if VAULT_ADDR is set, from Secret Manager otherwise."""
    global _client
    if os.environ.get("VAULT_ADDR"):
        return vault_client.read(name)
    if _client is None:
        _client = SecretManagerClient()
    project = os.environ["GOOGLE_CLOUD_PROJECT"]
    return _client.get_secret(f"projects/{project}/secrets/{name}/versions/latest")
