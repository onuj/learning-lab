terraform {
  required_providers {
    proxmox = {
      source  = "bpg/proxmox"
      version = "~> 0.125.2"
    }
  }
}

variable "proxmox_token" {
  type      = string
  sensitive = true
}

variable "proxmox_endpoint" {
  type        = string
  description = "Proxmox API address, such as https://pve.example.com:8006/"
}

provider "proxmox" {
  endpoint  = var.proxmox_endpoint
  api_token = var.proxmox_token
  insecure  = true
}
