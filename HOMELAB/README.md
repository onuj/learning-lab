# Kubernetes Cluster with GPU Node

## Create Proxmox template and configuration for OpenTofu


### Template

```bash
cd /var/lib/vz/template/iso && wget https://dl.rockylinux.org/pub/rocky/10/images/x86_64/Rocky-10-GenericCloud-Base.latest.x86_64.qcow2

qm create 9001 --name rocky10-template --memory 2048 --cpu x86-64-v3 --net0 virtio,bridge=vmbr0 --scsihw virtio-scsi-pci

qm set 9001 --scsi0 local-lvm:0,import-from=/var/lib/vz/template/iso/Rocky-10-GenericCloud-Base.latest.x86_64.qcow2

qm set 9001 --ide2 local-lvm:cloudinit

qm set 9001 --boot order=scsi0 --serial0 socket --vga serial0

qm template 9001
```

### User and Token

```bash
pveum user add tofu@pve --comment "OpenTofu automation"

pveum role add Tofu --privs "VM.Allocate VM.Audit VM.Clone VM.Config.CDROM VM.Config.CPU VM.Config.Cloudinit VM.Config.Disk VM.Config.HWType VM.Config.Memory VM.Config.Network VM.Config.Options VM.PowerMgmt VM.GuestAgent.Audit Datastore.AllocateSpace Datastore.Audit SDN.Audit SDN.Use Sys.Audit"

pveum acl modify / --users tofu@pve --roles Tofu

pveum user token add tofu@pve lab --privsep 0
```

## OpenTofu

Introducing new concepts for the Kubernetes cluster install: for loop

Using the `for_each` function allows the use of the template from Proxmox and create 3 VMs. To iterate through the different values for each iteration, use `each.` 

## Ansible

Definitely a more complex playbook. Claude wrote it out, but I had to read and understand what it wrote. Some new concepts here is the addition of a `vars.yml` file and use that to refer to some of the values of the tasks.