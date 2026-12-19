resource "proxmox_virtual_environment_vm" "k8s" {
  for_each = var.k8s_nodes

  name            = each.key
  node_name       = var.proxmox_node
  vm_id           = each.value.vm_id
  stop_on_destroy = true

  clone {
    vm_id = 9001
  }

  agent {
    enabled = false
  }

  cpu {
    cores = 2
    type  = "x86-64-v3"
  }

  memory {
    dedicated = 6144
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
        address = each.value.address
        gateway = var.vm_gateway
      }
    }

    user_account {
      username = var.vm_username
      keys     = [trimspace(file(pathexpand(var.ssh_public_key_file)))]
    }
  }
}
