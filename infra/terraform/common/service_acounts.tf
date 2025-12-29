# Service accounts are created via infra team terraform, should have access to shared cluster if there's any problem with it, contact them

data "google_service_account" "terraform" {
  project    = local.google_project
  account_id = "terraform"
}
resource "google_project_iam_member" "terraform-owner" {
  project = local.google_project
  role    = "roles/owner"
  member  = "serviceAccount:${data.google_service_account.terraform.email}"
}

resource "google_service_account_key" "terraform" {
  service_account_id = data.google_service_account.terraform.email
}

data "google_service_account" "deployer" {
  project    = "heu-k8s-${var.environment}"
  account_id = "${var.project}-deployer"
}

resource "google_project_iam_member" "deployer-owner" {
  project = local.google_project
  role    = "roles/owner"
  member  = "serviceAccount:${data.google_service_account.deployer.email}"
}

resource "google_service_account_key" "deployer" {
  service_account_id = data.google_service_account.deployer.name
  public_key_type    = "TYPE_X509_PEM_FILE"
}
