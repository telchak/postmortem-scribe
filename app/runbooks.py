"""Runbook tools.

Runbooks live in a git repository: markdown files under runbooks/<id>.md plus
an index.md catalogue. We read them over the git host's raw-content URL, so
there is nothing to clone or sync; RUNBOOKS_BASE_URL in .env says which
repository. Both tools follow the one contract that matters: they never raise,
they return a dict, and on failure that dict is {"error": ..., "hint": ...}.
"""

import os

import requests

_TIMEOUT_S = 10
_MAX_CHARS = 20_000
_NOT_CONFIGURED = {
    "error": "the runbook repository is not configured (RUNBOOKS_BASE_URL is unset)",
    "hint": "Tell the user, then draft without runbooks and note the gap under "
    "Follow-up actions.",
}


def _fetch(path: str) -> dict:
    """GET one file from the runbook repository. Returns content, or error + status."""
    base = os.environ.get("RUNBOOKS_BASE_URL", "").rstrip("/")
    if not base:
        return dict(_NOT_CONFIGURED)
    try:
        resp = requests.get(f"{base}/{path}", timeout=_TIMEOUT_S)
    except requests.RequestException as exc:
        return {"error": f"network error fetching {path}: {exc}", "status": None}
    if not resp.ok:
        return {
            "error": f"fetching {path} failed with HTTP {resp.status_code}",
            "status": resp.status_code,
        }
    # Some git hosts omit the charset header and requests then falls back to
    # latin-1, which mangles every non-ASCII character. Force UTF-8.
    resp.encoding = "utf-8"
    return {"content": resp.text[:_MAX_CHARS]}


def fetch_runbook(runbook_id: str) -> dict:
    """Fetch one operational runbook by its ID.

    Use this when the incident material references a runbook (e.g. "we
    followed checkout-latency") and you need its steps to fill in the
    postmortem's timeline or follow-up actions. If you are not sure of the
    exact ID, call list_runbooks first.

    Args:
        runbook_id: The runbook identifier, e.g. "checkout-latency".
            Case-insensitive; do not include a path or the .md extension.

    Returns:
        On success: {"runbook_id": ..., "content": "<markdown>"}.
        On failure: {"error": "<what went wrong>", "hint": "<what to do next>"}.
    """
    rid = runbook_id.strip().lower().removesuffix(".md")
    result = _fetch(f"runbooks/{rid}.md")
    if "content" in result:
        return {"runbook_id": rid, "content": result["content"]}
    if "hint" in result:  # not configured: already model-readable
        return result
    if result["status"] == 404:
        return {
            "error": f"no runbook with ID {rid!r}",
            "hint": "Call list_runbooks to see the available IDs and pick the closest "
            "match, or ask the user for the exact name. Never invent runbook steps.",
        }
    if result["status"] is None:
        return {
            "error": result["error"],
            "hint": "Transient network error: retry once. If it persists, draft "
            "without the runbook and say so.",
        }
    return {
        "error": result["error"],
        "hint": "Draft without the runbook and note the gap under Follow-up actions.",
    }


def list_runbooks() -> dict:
    """List the runbooks available in the runbook repository.

    Use this when a runbook ID from the incident material is not found, or to
    check which runbooks exist before drafting follow-up actions.

    Returns:
        On success: {"catalogue": "<markdown table with ID, title, service>"}.
        On failure: {"error": "<what went wrong>", "hint": "<what to do next>"}.
    """
    result = _fetch("index.md")
    if "content" in result:
        return {"catalogue": result["content"]}
    if "hint" in result:  # not configured: already model-readable
        return result
    return {
        "error": result["error"],
        "hint": "The runbook repository is unreachable or has no index.md. Draft "
        "without runbooks and say so in the Follow-up actions.",
    }
