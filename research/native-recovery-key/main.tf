variable "mode" { type = string }
variable "payload" { type = string }
variable "key" { type = string }
resource "terraform_data" "effect" {
  input = var.key
  provisioner "local-exec" {
    command = "python3 effect.py"
    environment = {
      MODE = var.mode
      PAYLOAD = var.payload
      LOGICAL_KEY = var.key
      NATIVE_ID = self.id
    }
  }
}
