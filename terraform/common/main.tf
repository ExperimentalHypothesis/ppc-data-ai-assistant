terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "6.32.0"
    }
    gitlab = {
      source = "gitlabhq/gitlab"
      version = "18.4.1"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
    vault = {
      source  = "hashicorp/vault"
      version = "4.8.0"
    }
  }
}

