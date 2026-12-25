"""Read the agent's credentials from HashiCorp Vault."""

import logging
import os
import time

import google.auth.transport.requests
import google.oauth2.id_token
import requests

log = logging.getLogger("vault_client")

_token = None
_token_expires = 0


def read(name: str) -> str:
    """Return the field `value` of a secret stored under VAULT_SECRETS_PATH."""
    address = os.environ["VAULT_ADDR"]
    response = requests.get(
        f"{address}/v1/{os.environ['VAULT_SECRETS_PATH']}/{name}",
        headers={"X-Vault-Token": _vault_token(address)},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["data"]["data"]["value"]


def _vault_token(address: str) -> str:
    """VAULT_TOKEN on a laptop; once deployed, a token obtained with our identity."""
    global _token, _token_expires
    if "VAULT_TOKEN" in os.environ:
        return os.environ["VAULT_TOKEN"]
    if time.monotonic() < _token_expires:
        return _token
    # Ask Google for a signed proof of who we are, made out to this Vault.
    proof = google.oauth2.id_token.fetch_id_token(
        google.auth.transport.requests.Request(), address
    )
    response = requests.post(
        f"{address}/v1/auth/agents/login",
        json={"role": os.environ["VAULT_ROLE"], "jwt": proof},
        timeout=10,
    )
    if not response.ok:
        raise RuntimeError(f"Vault refused the login: {response.text}")
    auth = response.json()["auth"]
    _token = auth["client_token"]
    _token_expires = time.monotonic() + auth["lease_duration"] - 60
    log.warning("vault: logged in with the role %s", os.environ["VAULT_ROLE"])
    return _token
