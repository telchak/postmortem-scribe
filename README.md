# postmortem-scribe

The example agent of the series [**Gemini Agent Platform in production**](https://medium.com/@scanachib): an [ADK](https://adk.dev/) agent that gathers what a team wrote during an incident, and drafts the report, called a postmortem.

Each article builds on the previous one, and each **tag** of this repository is the project exactly as it stands at the end of an article, so you can start from any article without redoing the earlier ones.

> This is the project at the end of part 8, *Multi-Agent Systems with ADK* (tag `part-8`). To follow the article from its beginning, take the tag `part-8-start`.

## Where to start

| Part | Article | Start from | Result |
|---|---|---|---|
| 1 | [Build Your First Agent with ADK and agents-cli](https://medium.com/@scanachib/build-your-first-agent-with-adk-and-agents-cli-7461f4fd9e04) ([FR](https://medium.com/@scanachib/cr%C3%A9ez-votre-premier-agent-avec-adk-et-agents-cli-2572cc3c476e)) | an empty directory | [`part-1`](https://github.com/telchak/postmortem-scribe/tree/part-1) |
| 2 | [Give Your Agent Tools: MCP Servers and Function Tools in ADK](https://medium.com/@scanachib/give-your-agent-tools-mcp-servers-and-function-tools-in-adk-37b049f19f6a) ([FR](https://medium.com/@scanachib/donnez-des-outils-%C3%A0-votre-agent-serveurs-mcp-et-outils-dans-adk-85339f425b08)) | `part-1` | [`part-2`](https://github.com/telchak/postmortem-scribe/tree/part-2) |
| 3 | [Deploy Your First Agent on Vertex AI Agent Runtime](https://medium.com/@scanachib/deploy-your-first-agent-on-vertex-ai-agent-runtime-14d97cd48035) ([FR](https://medium.com/@scanachib/d%C3%A9ployez-votre-premier-agent-sur-vertex-ai-agent-runtime-e9faaff28d12)) | `part-2` | [`part-3`](https://github.com/telchak/postmortem-scribe/tree/part-3) |
| 4 | [OpenTelemetry Observability of ADK Agents](https://medium.com/@scanachib/opentelemetry-observability-of-adk-agents-b957342380bb) ([FR](https://medium.com/@scanachib/observabilit%C3%A9-opentelemetry-des-agents-adk-6db8c4966ff2)) | `part-3` | [`part-4`](https://github.com/telchak/postmortem-scribe/tree/part-4) |
| 5 | [Secrets Management for ADK Agents](https://medium.com/@scanachib/secrets-management-for-adk-agents-a699f53a1a52) ([FR](https://medium.com/@scanachib/gestion-des-secrets-pour-les-agents-adk-bcf5a7c682da)) | [`part-5-start`](https://github.com/telchak/postmortem-scribe/tree/part-5-start) | [`part-5`](https://github.com/telchak/postmortem-scribe/tree/part-5) |
| 6 | [Agent Identity in Gemini Agent Platform: Your Agent as a First-Class IAM Principal](https://medium.com/@scanachib/agent-identity-in-gemini-agent-platform-your-agent-as-a-first-class-iam-principal-1b9e6b568269) ([FR](https://medium.com/@scanachib/agent-identity-dans-gemini-agent-platform-votre-agent-comme-principal-iam-%C3%A0-part-enti%C3%A8re-d96da8f9f250)) | [`part-6-start`](https://github.com/telchak/postmortem-scribe/tree/part-6-start) | [`part-6`](https://github.com/telchak/postmortem-scribe/tree/part-6) |
| 7 | Guardrails for ADK Agents: Model Armor, Rules in Code and Human Approval | [`part-7-start`](https://github.com/telchak/postmortem-scribe/tree/part-7-start) | [`part-7`](https://github.com/telchak/postmortem-scribe/tree/part-7) |
| 8 | Multi-Agent Systems with ADK: Connecting Agents with the A2A Protocol | [`part-8-start`](https://github.com/telchak/postmortem-scribe/tree/part-8-start) | [`part-8`](https://github.com/telchak/postmortem-scribe/tree/part-8) |

More parts are on the way.

## What each tag adds

- `part-1`: the agent scaffolded with agents-cli 1.19.0, its instruction in `app/instruction.md`, and the model pinned to `gemini-4-hydrogen` with thinking level `MEDIUM`.
- `part-2`: the Atlassian MCP toolset, the runbook tools and their tests.
- `part-3`: the Agent Runtime deployment layer (adapter, optional Terraform stack) and a test that pins ADK's per-event-loop Gemini client.
- `part-4`: OpenTelemetry export (`app/telemetry.py`) and a replay script.
- `part-5-start`: every credential now goes through one function, `get_secret()` in `app/secret_store.py`. Here it reads `.env`; part 5 changes where it reads.
- `part-5`: `get_secret()` reads Google Cloud Secret Manager, or HashiCorp Vault when `VAULT_ADDR` is set, and keeps each value for five minutes. `deployment/vault/` sets up Vault for several agents with Terraform.
- `part-6-start`: an agent without any secret. The Confluence tools are gone, with the code that looked after their token (`app/secret_store.py`, `app/vault_client.py` and `deployment/vault/` stay in the tag `part-5`). `samples/` holds the files and the table of a made-up incident.
- `part-6`: `app/google_tools.py` connects the agent to Google's own MCP servers for Cloud Storage and BigQuery, with the identity of whoever runs it: you on a laptop, the agent itself once deployed.
- `part-7-start`: a second made-up incident, `samples/INC-2058`. Two of its files contain a text written by a stranger. `samples/setup.sh` creates the buckets and the table, `samples/allow.sh` lets a deployed agent read them, and `samples/ask.py` is a very small application that talks to the agent.
- `part-7`: the guardrails. Model Armor checks what the tools bring back, and a rule refuses to save a text that links to an unknown site (`app/guardrails.py`). The agent can now save the postmortem in a bucket, once a person has said yes.
- `part-8-start`: a second agent, `on-call-assistant/`, which belongs to another team. It does not know the first one yet. `samples/setup.sh` now creates the template of Model Armor too, `samples/allow.sh` gives the first agent all its permissions, and `samples/allow_on_agent.py` adds a line to the list of a deployed agent.
- `part-8`: the two agents work together. `app/for_others.py` decides what ours offers to other agents, and what leaves it. `on-call-assistant/app/colleagues.py` lets the assistant ask, and shows who it is.

## Get a tag

```bash
git clone --branch part-8 https://github.com/telchak/postmortem-scribe.git
cd postmortem-scribe
```

No git? Every tag has a zip, for example [part-8](https://github.com/telchak/postmortem-scribe/archive/refs/tags/part-8.zip). To see exactly what an article changes, compare two tags: `git diff part-8-start part-8`.

## Run it

You need [uv](https://docs.astral.sh/uv/), [agents-cli](https://google.github.io/agents-cli/) (`uv tool install google-agents-cli`), the [Google Cloud SDK](https://cloud.google.com/sdk/docs/install), and a Google Cloud project with the Vertex AI API enabled.

```bash
uv sync
uv run pytest tests/unit                  # needs no credentials and makes no calls to Google
cp .env.example .env                      # then put your project ID on the three lines that say my-project
gcloud auth login                         # signs you in for the gcloud commands
gcloud auth application-default login     # signs you in for the programs you run
samples/setup.sh my-project               # creates two buckets, a table, and the settings of the scanner
agents-cli playground                     # chat with the agent locally
```

The integration tests and the deployment need cloud access, as the articles explain.

## Going further with Agent Identity

The two recipes below need the name of your agent's identity. The deploy command prints it (`Agent Identity: principal://...`), but you can also build it, because it only contains numbers that you already have:

```bash
export PROJECT=my-project
export PROJECT_NUMBER=$(gcloud projects describe $PROJECT --format='value(projectNumber)')
export ORG_ID=$(gcloud projects get-ancestors $PROJECT --format='value(id,type)' | awk '$2=="organization"{print $1}')
export ENGINE_ID=1234567890123456789    # the last part of the agent's name in deployment_metadata.json

export AGENT="principal://agents.global.org-$ORG_ID.system.id.goog/resources/aiplatform/projects/$PROJECT_NUMBER/locations/europe-west1/reasoningEngines/$ENGINE_ID"
```

If your project does not belong to an organization, `ORG_ID` is empty: write `proj-$PROJECT_NUMBER` instead of `org-$ORG_ID`.

### Move an agent that runs with a service account

The agent keeps its ID and its address, but its identity changes, and the permissions of the service account do not follow. So give them to the new identity first. IAM accepts its name even before the move.

1. Give `$AGENT` the roles that the service account has on your data: buckets, secrets, datasets. For a secret, for example:

   ```bash
   gcloud secrets add-iam-policy-binding my-secret --project=$PROJECT \
       --member="$AGENT" --role="roles/secretmanager.secretAccessor"
   ```

2. Deploy again, with `--agent-identity`:

   ```bash
   agents-cli deploy --project $PROJECT --region europe-west1 --agent-identity
   ```

   If the deployment fails, the previous version keeps running, with its service account.

3. Try the agent. To go back, deploy with `--no-agent-identity --service-account` and the email address of the service account.
4. Once you are sure, take the roles back from the service account, then delete it.

### HashiCorp Vault with an agent identity

In part 5, the agent logs in to Vault with a proof that Google signs for its service account. The same code (`app/vault_client.py`, in the tag `part-5`) works with an agent identity. Vault must only expect another signature and another name, so run these two commands of part 5 again, with these values:

```bash
export ISSUER="https://sts.googleapis.com/v1/organizations/$ORG_ID/locations/global/workloadIdentityPools/agents.global.org-$ORG_ID.system.id.goog"

vault write auth/agents/config \
    oidc_discovery_url=$ISSUER \
    bound_issuer=$ISSUER

vault write auth/agents/role/postmortem-scribe - <<EOF
{
  "role_type": "jwt",
  "user_claim": "sub",
  "bound_claims": {"sub": "${AGENT/principal:/spiffe:}"},
  "bound_audiences": ["$VAULT_ADDR"],
  "token_policies": ["postmortem-scribe"],
  "token_ttl": "1h"
}
EOF
```

The name is the one of the agent's identity, with `spiffe:` instead of `principal:`. From then on, the service account can no longer log in there.

## What is not in this repository

Your cloud. `.env` and `deployment_metadata.json` are git-ignored, and the articles show how to create the rest: the project, the buckets, the table and the deployed agent.

Dependencies are pinned in `uv.lock` (agents-cli 1.19.0 scaffold, ADK 2.17.1 at this tag).
