terraform {
  backend "gcs" {
    bucket = "heu-ai-default-terraform-state-pre-prod"
    prefix = "ppc-oncall-assist"
  }
}


module "common" {
  source = "../common"
  environment = "pre-prod"
  vault_access_token = var.vault_access_token
}
