"""The smallest application that can talk to the agent, and say yes or no.

It sends your question. When the agent needs somebody's approval, it shows what
the agent is about to do, and sends your answer back.

    uv run samples/ask.py "$AGENT" "Draft the postmortem of INC-2031 and save it."

The first value is the name of a deployed agent, or the address of a local one,
such as http://127.0.0.1:8080
"""

import sys

import google.auth
import httpx
from google.auth.transport.requests import Request

AGENT, QUESTION = sys.argv[1:3]
ADDRESS = AGENT
if "projects/" in AGENT:
    # principal://.../projects/123/locations/europe-west1/reasoningEngines/456
    engine = AGENT[AGENT.index("projects/") :]
    region = engine.split("/")[3]
    ADDRESS = f"https://{region}-aiplatform.googleapis.com"
    ADDRESS += f"/reasoningEngines/v1/{engine}/api"

me, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])


def post(path: str, body: dict):
    me.refresh(Request())
    headers = {"Authorization": f"Bearer {me.token}"}
    answer = httpx.post(ADDRESS + path, json=body, headers=headers, timeout=300)
    answer.raise_for_status()
    return answer.json()


session = post("/apps/app/users/me/sessions", {})["id"]


def send(part: dict) -> list[dict]:
    """Send one message to the agent, and return the parts of its answer."""
    body = {"appName": "app", "userId": "me", "sessionId": session}
    body["newMessage"] = {"role": "user", "parts": [part]}
    contents = [event.get("content") or {} for event in post("/run", body)]
    return [part for content in contents for part in content.get("parts") or []]


def approved(wanted: dict) -> bool:
    """Show what the agent is about to do, and ask the person at the keyboard."""
    print(f"\nThe agent wants to use {wanted['name']}:\n")
    for name, value in wanted["args"].items():
        print(f"{name}: {value}\n")
    return input("Approve? [y/n] ").strip().lower() == "y"


message = {"text": QUESTION}
while message:
    parts, message = send(message), None
    for part in parts:
        if part.get("text") and not part.get("thought"):
            print(part["text"])
        call = part.get("functionCall") or {}
        if call.get("name") == "adk_request_confirmation":
            yes = approved(call["args"]["originalFunctionCall"])
            answer = {"id": call["id"], "name": call["name"]}
            message = {"functionResponse": {**answer, "response": {"confirmed": yes}}}
