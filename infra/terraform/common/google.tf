provider "google" {
  project = "heu-${var.project}-${var.environment}"
  zone = var.region
}

data "google_project" "project" {
  project_id = "heu-${var.project}-${var.environment}"
}

data "google_compute_network" "network" {
  name    = "network-${var.environment}"
  project = "heu-host-${var.environment}"
}
