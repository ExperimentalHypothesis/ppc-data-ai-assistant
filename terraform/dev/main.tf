terraform {
  backend "gcs" {
    bucket = "heu-ai-default-terraform-state-dev"
    prefix = "ppc-oncall-assist"
  }
}


module "common" {
  source = "../common"
  environment = "dev"
  vault_access_token = var.vault_access_token
}
