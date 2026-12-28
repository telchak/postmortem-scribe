# on-call-assistant

The agent of another team: it helps the person who is on call. In real life, it would have its own repository. It is here so that you clone only once.

For now, it knows one thing: which team looks after a service. Part 8 connects it to `postmortem_scribe`, the agent at the root of this repository, which knows the past incidents.

```bash
uv sync
uv run pytest tests/unit    # needs no credentials and makes no calls to Google
agents-cli playground
```

- `app/agent.py`: the assistant and its own tool.
- `app/show_pass.py`: how it will prove who it is when it asks another agent.
