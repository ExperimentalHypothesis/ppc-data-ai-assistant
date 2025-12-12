provider "vault" {
  address = "https://vault.secrets.${var.environment}.heu.group/"
  token   = var.vault_access_token
}

data "vault_kv_secret_v2" "gitlab_token" {
  mount = "kv-${var.project}"
  name = "gitlab-token"
}
