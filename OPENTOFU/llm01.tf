resource "proxmox_virtual_environment_vm" "llm01" {
  name            = "llm01"
  node_name       = var.proxmox_node
  vm_id           = 203
  stop_on_destroy = true
  started         = false

  clone {
    vm_id = 9001
  }

  agent {
    enabled = false
  }

  cpu {
    cores = 4
    type  = "x86-64-v3"
  }

  memory {
    dedicated = 8192
  }

  disk {
    datastore_id = "local-lvm"
    interface    = "scsi0"
    size         = 40
  }

  network_device {
    bridge = "vmbr0"
  }

  initialization {
    ip_config {
      ipv4 {
        address = var.llm_vm_address
        gateway = var.vm_gateway
      }
    }

    user_account {
      username = var.vm_username
      keys     = [trimspace(file(pathexpand(var.ssh_public_key_file)))]
    }
  }
}
