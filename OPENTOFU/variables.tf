variable "proxmox_node" {
  type        = string
  description = "Name of the Proxmox server that runs the VM"
}

variable "vm_address" {
  type        = string
  description = "VM address with prefix length, such as 192.0.2.10/24"
}

variable "vm_gateway" {
  type        = string
  description = "Router address, such as 192.0.2.1"
}

variable "vm_username" {
  type        = string
  description = "Login user that cloud-init creates"
}

variable "ssh_public_key_file" {
  type        = string
  description = "Path to the SSH public key to install"
}

variable "gitlab_vm_address" {
  type        = string
  description = "IP for GitLab"
}

variable "llm_vm_address" {
  type        = string
  description = "IP for llm vm"
}

variable "ai_vm_address" {
  type        = string
  description = "IP for the AI server"
}