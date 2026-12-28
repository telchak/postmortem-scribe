# on-call-assistant

The agent of another team: it helps the person who is on call. In real life, it would have its own repository. It is here so that you clone only once.

It knows one thing by itself, which team looks after a service. For the past incidents, it asks `postmortem_scribe`, the agent at the root of this repository.

```bash
uv sync
uv run pytest tests/unit    # needs no credentials and makes no calls to Google
agents-cli playground       # once the postmortem agent is running, as part 8 explains
```

- `app/agent.py`: the assistant and its own tool.
- `app/colleagues.py`: the agents that it can ask.
- `app/show_pass.py`: how it proves who it is when it asks.
