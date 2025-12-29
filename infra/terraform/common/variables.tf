variable "vault_access_token" {
  type = string
  description = "Access token to Vault. This is a master key for accessing all other password and secrets. It is the only value needed to be defined in terraform.tfvars for local run."
}

variable "environment" {
  type = string
  description = "Can be dev, pre-prod or prod. Defined in each environment subdirectory."
}

variable "project" {
  type = string
  description = "The name of the project as was created in infra dev-project repo (the name can be found in GCP cloud as well)."
  default = "ai"
}

variable "gitlab_project_path" {
  type = string
  description = "Path to the project in Gitlab (without base URL)"
  default = "ppc-data/ai-oncall-asistent"
}

variable "region" {
  type = string
  description = "Geographical region where Google cluster should be located."
  default = "europe-west3"
}

variable "gitlab_base_url" {
  type = string
  description = "Base URL for Heureka gitlab repositories"
  default = "https://gitlab.heu.group/"
}

variable "gitlab_group_name" {
  type = string
  description = "Name of the Gitlab group"
  default = "ppc-data"
}

variable "postgresql" {
  type = object({
    version                        = string
    machine_type                   = string
    availability_type              = string
    backup_enabled                 = bool
    point_in_time_enabled          = bool
    max_connections                = number
    shared_buffers                 = number
    effective_cache_size           = number
    maintenance_work_mem           = number
    default_statistics_target      = number
    work_mem                       = number
    wal_buffers                    = number
    min_wal_size                   = number
    max_wal_size                   = number
    disk_autoresize                = bool
    disk_size                      = optional(number)
  })
  default = {
    version                        = "POSTGRES_17"
    machine_type                   = "db-f1-micro"
    availability_type              = "ZONAL"
    backup_enabled                 = false
    point_in_time_enabled          = false
    max_connections                = 100
    shared_buffers                 = 19776 # 152 Mb
    effective_cache_size           = 59328 # 474 Mb
    maintenance_work_mem           = 39552 # 39 Mb
    default_statistics_target      = 100
    work_mem                       = 760 # 760 Kb
    wal_buffers                    = 593 # 4.7 MB
    min_wal_size                   = 2048
    max_wal_size                   = 8192
    disk_autoresize                = false
    disk_size                      = null
  }
}

locals {
  google_project = "heu-${var.project}-${var.environment}"
}
