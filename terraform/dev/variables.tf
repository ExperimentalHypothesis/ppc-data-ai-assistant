variable "vault_access_token" {
  type = string
  description = "Access token to Vault. This is a master key for accessing all other password and secrets. It is the only value needed to be defined in terraform.tfvars for local run."
}
