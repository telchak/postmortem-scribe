# postmortem-scribe

The example agent of the series [**Gemini Agent Platform in production**](https://medium.com/@scanachib): an [ADK](https://adk.dev/) agent that reads incident notes from Confluence through Atlassian's MCP server, fetches runbooks, and drafts postmortems.

Each article builds on the previous one, and each **tag** of this repository is the project exactly as it stands at the end of an article, so you can start from any article without redoing the earlier ones.

> This is the project at the end of part 1 (tag `part-1`).

## Where to start

| Part | Article | Start from | Result |
|---|---|---|---|
| 1 | [Build Your First Agent with ADK and agents-cli](https://medium.com/@scanachib/build-your-first-agent-with-adk-and-agents-cli-7461f4fd9e04) ([FR](https://medium.com/@scanachib/cr%C3%A9ez-votre-premier-agent-avec-adk-et-agents-cli-2572cc3c476e)) | an empty directory | [`part-1`](https://github.com/telchak/postmortem-scribe/tree/part-1) |

More parts are on the way.

## What each tag adds

- `part-1`: the agent scaffolded with agents-cli 1.19.0, its instruction in `app/instruction.md`, and the model pinned to `gemini-4-hydrogen` with thinking level `MEDIUM`.

## Get a tag

```bash
git clone --branch part-1 https://github.com/telchak/postmortem-scribe.git
cd postmortem-scribe
```

No git? Every tag has a zip, for example [part-1](https://github.com/telchak/postmortem-scribe/archive/refs/tags/part-1.zip).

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

Your credentials and your cloud. `.env` is git-ignored, and the articles show how to create the rest: the project, the service account, the secrets and the engine.

Dependencies are pinned in `uv.lock` (agents-cli 1.19.0 scaffold, ADK 2.17.1 at this tag).
