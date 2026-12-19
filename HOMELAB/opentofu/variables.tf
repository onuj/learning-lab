variable "proxmox_node" {
  type        = string
  description = "Name of the Proxmox server that runs the cluster VMs"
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

variable "k8s_nodes" {
  type = map(object({
    vm_id   = number
    address = string
  }))
  description = "One entry per cluster VM. The key becomes the VM name"
}
