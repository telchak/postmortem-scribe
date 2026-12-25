# Vault for several agents: one store, one login, one policy for all of them.
# To add an agent, add an entry to `local.agents`.

terraform {
  required_version = ">= 1.5"
  required_providers {
    vault = {
      source  = "hashicorp/vault"
      version = "~> 5.0"
    }
  }
}

variable "vault_address" {
  description = "Address of your Vault, without a trailing slash. Agents must ask for a proof made out to it."
  type        = string
}

variable "project_id" {
  description = "Google Cloud project of the agents' service accounts."
  type        = string
}

locals {
  agents = {
    postmortem-scribe = {
      team     = "sre"
      identity = "postmortem-scribe-app@${var.project_id}.iam.gserviceaccount.com"
    }
  }
}

# The store: a folder per agent, a folder per team, and one shared by everybody.
resource "vault_mount" "agent_platform" {
  path    = "agent-platform"
  type    = "kv"
  options = { version = "2" }
}

# The login: Vault accepts identities signed by Google.
resource "vault_jwt_auth_backend" "agents" {
  path               = "agents"
  type               = "jwt"
  description        = "Agents, authenticated by a Google ID token"
  oidc_discovery_url = "https://accounts.google.com"
  bound_issuer       = "https://accounts.google.com"
}

# The policy: Vault fills in the agent and the team of whoever is logged in.
resource "vault_policy" "agents" {
  name   = "agents"
  policy = <<-EOT
    path "${vault_mount.agent_platform.path}/data/agents/{{identity.entity.metadata.agent}}/*" {
      capabilities = ["read"]
    }
    path "${vault_mount.agent_platform.path}/data/teams/{{identity.entity.metadata.team}}/*" {
      capabilities = ["read"]
    }
    path "${vault_mount.agent_platform.path}/data/shared/*" {
      capabilities = ["read"]
    }
  EOT
}

# The role: any service account of the project may log in and gets that policy.
resource "vault_jwt_auth_backend_role" "agents" {
  backend           = vault_jwt_auth_backend.agents.path
  role_name         = "agents"
  role_type         = "jwt"
  bound_audiences   = [var.vault_address]
  bound_claims_type = "glob"
  bound_claims      = { email = "*@${var.project_id}.iam.gserviceaccount.com" }
  user_claim        = "email"
  token_policies    = [vault_policy.agents.name]
  token_ttl         = 3600
  token_max_ttl     = 43200
}

# Who is who: ties each service account to an agent and its team.
resource "vault_identity_entity" "agent" {
  for_each = local.agents
  name     = "agent-${each.key}"
  metadata = { agent = each.key, team = each.value.team }
}

resource "vault_identity_entity_alias" "agent" {
  for_each       = local.agents
  name           = each.value.identity
  mount_accessor = vault_jwt_auth_backend.agents.accessor
  canonical_id   = vault_identity_entity.agent[each.key].id
}
