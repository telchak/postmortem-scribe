# postmortem-scribe

The example agent of the series [**Gemini Agent Platform in production**](https://medium.com/@scanachib): an [ADK](https://adk.dev/) agent that reads incident notes from Confluence through Atlassian's MCP server, fetches runbooks, and drafts postmortems.

Each article builds on the previous one, and each **tag** of this repository is the project exactly as it stands at the end of an article, so you can start from any article without redoing the earlier ones.

> The `main` branch is the project at the end of part 4 (tag `part-4`). For parts 5 to 8, start from their own tags, listed below.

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
git clone --branch part-4 https://github.com/telchak/postmortem-scribe.git
cd postmortem-scribe
```

No git? Every tag has a zip, for example [part-4](https://github.com/telchak/postmortem-scribe/archive/refs/tags/part-4.zip). To see exactly what an article changes, compare two tags: `git diff part-3 part-4`.

## Run it

You need [uv](https://docs.astral.sh/uv/), [agents-cli](https://google.github.io/agents-cli/) (`uv tool install google-agents-cli`), the [Google Cloud SDK](https://cloud.google.com/sdk/docs/install), and a Google Cloud project with the Vertex AI API enabled.

```bash
uv sync
uv run pytest tests/unit                  # needs no credentials and makes no calls to Google
cp .env.example .env                      # then fill in the values the article asks for
gcloud auth application-default login
agents-cli playground                     # chat with the agent locally
```

The integration tests and the deployment need cloud access, as the articles explain.

## What is not in this repository

Your credentials and your cloud. `.env` and `deployment_metadata.json` are git-ignored, and the articles show how to create the rest: the project, the service account, the secrets and the engine.

Dependencies are pinned in `uv.lock` (agents-cli 1.19.0 scaffold, ADK 2.17.1 at this tag).
