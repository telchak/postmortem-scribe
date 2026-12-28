"""Add a line to the list of a deployed agent: who may do what with it.

    uv run samples/allow_on_agent.py "$SCRIBE" --member "$ASSISTANT" --role ROLE

There is no gcloud command for this list yet. The script reads the list, adds the
line, and writes the whole list back. Safe to run again.
"""

import argparse

import google.auth
from google.auth.transport.requests import AuthorizedSession

parser = argparse.ArgumentParser()
parser.add_argument("agent", help="the name that the deploy command printed")
parser.add_argument("--member", required=True)
parser.add_argument("--role", required=True)
args = parser.parse_args()

# principal://.../projects/123/locations/europe-west1/reasoningEngines/456
engine = args.agent[args.agent.index("projects/") :]
region = engine.split("/")[3]
ADDRESS = f"https://{region}-aiplatform.googleapis.com/v1/{engine}"

me, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
google_cloud = AuthorizedSession(me)


def post(action: str, body: dict) -> dict:
    answer = google_cloud.post(f"{ADDRESS}:{action}", json=body)
    answer.raise_for_status()
    return answer.json()


policy = post("getIamPolicy", {})
line = {"role": args.role, "members": [args.member]}
policy.setdefault("bindings", []).append(line)
for binding in post("setIamPolicy", {"policy": policy})["bindings"]:
    print(binding["role"], *binding["members"], sep="\n    ")
