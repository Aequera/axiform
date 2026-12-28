variable "directory" {
  type = string
  default = "allowed"
}
variable "identifier" {
  type = string
  default = "1234567"
}
resource "terraform_data" "source" {
  input = var.identifier
}
locals {
  relative = "${var.directory}/${terraform_data.source.output}.json"
}
resource "terraform_data" "effect_contract" {
  input = {
    relative = local.relative
    contents = jsonencode({id=terraform_data.source.output})
  }
  lifecycle {
    precondition {
      condition = can(regex("^allowed/[1-9][0-9]{6}\\.json$",local.relative))
      error_message = "Expected a seven-digit filename in the allowed relative directory."
    }
  }
}
