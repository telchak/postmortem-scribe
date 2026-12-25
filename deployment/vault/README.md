# Vault for several agents

The article sets up Vault by hand, for one agent: one policy and one role with its name on them. With ten agents, that is ten of each. This Terraform does it once for all of them: a single policy, which Vault fills in with the agent and the team of whoever is logged in.

```
agent-platform/
├── agents/<agent>/   read by that agent only
├── teams/<team>/     read by the agents of that team
└── shared/           read by every agent
```

## Apply it

You need Terraform 1.5 or later and an administrator token for your Vault.

```bash
export VAULT_ADDR=https://vault.example.com
export VAULT_TOKEN=...            # in your shell only
terraform init
terraform apply -var vault_address=$VAULT_ADDR -var project_id=my-project
```

Store the agent's token in its folder, from the root of the repository:

```bash
uv run python scripts/atlassian_header.py you@example.com \
  | vault kv put -mount=agent-platform agents/postmortem-scribe/atlassian-mcp-auth value=-
```

Then give the agent these three settings and deploy it:

```
VAULT_ADDR=https://vault.example.com
VAULT_ROLE=agents
VAULT_SECRETS_PATH=agent-platform/data/agents/postmortem-scribe
```

## Good to know

- **A service account without an entry in `local.agents`** can log in, and reads `shared/` only.
- **An agent that has already logged in to this Vault** makes the first apply stop on `entity alias ... already exists`: Vault created a bare entry for it at its first login. Import that entry under the ID given at the end of the message, then apply again:

  ```bash
  terraform import -var vault_address=$VAULT_ADDR -var project_id=my-project \
    'vault_identity_entity_alias.agent["postmortem-scribe"]' <id-from-the-error>
  ```
