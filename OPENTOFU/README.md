# Work with OpenTofu to Manage Proxmox

## Starting from scratch

Stop existing VMs in Proxmox:
```bash
for id in 101 102 103 100; do qm shutdown $id; done
```

Confirm status of VMs:
```bash
qm list
```

Remove once verified VMs are stopped:
```bash
for id in 101 102 103 100; do qm destroy $id --purge; done
```

## Create VM template for OpenTofu

Need to create a VM template for OpenTofu to use in later phases.

Starting with the initial configurations:
```bash
qm create 9000 --name debian13-template --memory 2048 --net0 virtio,bridge=vmbr0 --scsihw virtio-scsi-pci

qm set 9000 --scsi0 local-lvm:0,import-from=/var/lib/vz/template/iso/debian-13-genericcloud-amd64.qcow2

qm set 9000 --ide2 local-lvm:cloudinit

qm set 9000 --boot order=scsi0

qm set 9000 --serial0 socket --vga serial0

qm template 9000

qm config 9000
```

In my own words, this is my understanding:

- Creates the baseline configuration of the VM
- Need to use the `template` option to actually have a template for OpenTofu to use.
- Verify the configuration of the template by using the `config` option.

## Create the service account for OpenTofu to use

Needs a user:
```bash
pveum user add tofu@pve --comment "OpenTofu automation"
```

Create the roles the user:
```bash
pveum role add Tofu --privs "VM.Allocate VM.Audit VM.Clone VM.Config.CDROM VM.Config.CPU VM.Config.Cloudinit VM.Config.Disk VM.Config.HWType VM.Config.Memory VM.Config.Network VM.Config.Options VM.PowerMgmt VM.GuestAgent.Audit Datastore.AllocateSpace Datastore.Audit SDN.Audit SDN.Use Sys.Audit"
```

Attach the role to the user:
```bash
pveum acl modify / --users tofu@pve --roles Tofu
```

Create the API token to use:
```bash
pveum user token add tofu@pve lab --privsep 0
```

The `--privsep 0` means that the token will not have separate permissions than the user role(s).

## OpenTofu ready

```bash
# Install OpenTofu
brew install opentofu

# Export token
read -rs TF_VAR_proxmox_token
export TF_VAR_proxmox_token

# Test connection
curl -ski -H "Authorization: PVEAPIToken=$TF_VAR_proxmox_token" https://<proxmox_ip>:<proxmox_port>/api2/json/nodes/<proxmoxhostname>/qemu
```
