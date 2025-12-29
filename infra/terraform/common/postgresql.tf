locals {
  pg_database_user = "ppc-oncall-assist"
  pg_database_name = "ppc-oncall-assist"
}

resource "random_password" "database_user_password" {
  length  = 24
  special = false
}

resource "google_sql_database_instance" "postgres" {
  name                = "postgresql-db"
  database_version    = var.postgresql.version
  region              = "europe-west3"
  deletion_protection = false
  project             = data.google_project.project.project_id

  settings {
    tier                        = var.postgresql.machine_type
    edition                     = "ENTERPRISE"
    deletion_protection_enabled = false
    availability_type           = var.postgresql.availability_type
    disk_autoresize             = var.postgresql.disk_autoresize
    disk_size                   = var.postgresql.disk_size

    database_flags {
      name  = "max_connections"
      value = var.postgresql.max_connections
    }

    database_flags {
      name  = "shared_buffers"
      value = var.postgresql.shared_buffers
    }

    database_flags {
      name  = "effective_cache_size"
      value = var.postgresql.effective_cache_size
    }

    database_flags {
      name  = "maintenance_work_mem"
      value = var.postgresql.maintenance_work_mem
    }

    database_flags {
      name  = "random_page_cost"
      value = 1.1
    }

    database_flags {
      name  = "default_statistics_target"
      value = var.postgresql.default_statistics_target
    }

    database_flags {
      name  = "work_mem"
      value = var.postgresql.work_mem
    }

    database_flags {
      name  = "temp_file_limit"
      value = "2147483647"
    }

    database_flags {
      name  = "wal_buffers"
      value = var.postgresql.wal_buffers
    }

    database_flags {
      name  = "min_wal_size"
      value = var.postgresql.min_wal_size
    }

    database_flags {
      name  = "max_wal_size"
      value = var.postgresql.max_wal_size
    }

    database_flags {
      name  = "autovacuum_vacuum_scale_factor"
      value = 0.2
    }

    database_flags {
      name  = "autovacuum_vacuum_cost_delay"
      value = 2
    }

    database_flags {
      name  = "autovacuum_naptime"
      value = 60
    }

    database_flags {
      name  = "autovacuum_max_workers"
      value = 3
    }

    ip_configuration {
      ipv4_enabled    = false
      private_network = data.google_compute_network.network.id
    }

    maintenance_window {
      day  = "1"
      hour = "4"
    }

    backup_configuration {
      enabled                        = var.postgresql.backup_enabled
      point_in_time_recovery_enabled = var.postgresql.point_in_time_enabled
      location                       = "eu"
      start_time                     = "00:30"
    }

    insights_config {
      query_insights_enabled  = true
      query_string_length     = 1024
      record_application_tags = false
      record_client_address   = false
    }
  }
}

resource "google_sql_database" "database" {
  name     = local.pg_database_name
  instance = google_sql_database_instance.postgres.name
  project  = data.google_project.project.project_id
}

resource "google_sql_user" "user" {
  instance = google_sql_database_instance.postgres.name
  name     = local.pg_database_user
  password_wo = random_password.database_user_password.result
  project  = data.google_project.project.project_id
}

resource "vault_generic_secret" "postgresql" {
  path = "kv-${var.project}/postgresql" # todo maybe rename
  data_json = jsonencode({
    DATABASE_HOST     = google_sql_database_instance.postgres.private_ip_address,
    DATABASE_NAME     = google_sql_database.database.name,
    DATABASE_USER     = google_sql_user.user.name,
    DATABASE_PASSWORD = random_password.database_user_password.result
  })
}
