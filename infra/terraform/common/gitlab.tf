provider "gitlab" {
  alias    = "project"
  token    = data.vault_kv_secret_v2.gitlab_token.data["gitlab-project-token"]
  base_url = var.gitlab_base_url
}

provider "gitlab" {
  alias    = "group"
  token    = data.vault_kv_secret_v2.gitlab_token.data["gitlab-group-token"]
  base_url = var.gitlab_base_url
}

data "gitlab_project" "project" {
  provider            = gitlab.project
  path_with_namespace = var.gitlab_project_path
}

data "gitlab_group" "group" {
  provider  = gitlab.group
  full_path = var.gitlab_group_name
}

resource "gitlab_project_variable" "terraform_service_account_key" {
  provider           = gitlab.project
  project            = data.gitlab_project.project.id
  environment_scope  = var.environment
  key                = "TF_SA_KEY"
  value              = base64decode(google_service_account_key.terraform.private_key)
  protected          = false
}

resource "gitlab_group_variable" "gitlab_service_account_key" {
  provider  = gitlab.group
  group     = data.gitlab_group.group.id
  key       = "GCP_SA_${upper(replace(var.environment, "-", "_"))}"
  value     = base64decode(google_service_account_key.deployer.private_key)
  protected = false
}
