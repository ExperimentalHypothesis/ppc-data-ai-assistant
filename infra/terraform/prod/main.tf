terraform {
  backend "gcs" {
    bucket = "heu-ai-default-terraform-state-prod"
    prefix = "ppc-oncall-assist"
  }
}


module "common" {
  source = "../common"
  environment = "prod"
  vault_access_token = var.vault_access_token
}
