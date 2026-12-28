terraform {
  required_providers {
    random = {
      source = "hashicorp/random"
      version = "= 3.4.3"
    }
    local = {
      source = "hashicorp/local"
      version = "= 2.2.3"
    }
  }
}
variable "directory" {
  type = string
  default = "allowed"
}
resource "random_integer" "id" {
  min = 1000000
  max = 9999999
}
locals {
  relative = "${var.directory}/${random_integer.id.id}.json"
}
resource "local_file" "out" {
  filename = "${path.root}/${local.relative}"
  content = jsonencode({id=random_integer.id.id, marker="Axiform synthetic local test"})
  lifecycle {
    precondition {
      condition = can(regex("^allowed/[1-9][0-9]{6}\\.json$", local.relative))
      error_message = "Expected a seven-digit filename in the allowed relative directory."
    }
  }
}
