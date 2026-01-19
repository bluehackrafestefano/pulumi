# Pulumi Azure VM Creation (Python – Azure Native)

This guide walks through creating a **Virtual Machine in Azure using Pulumi (Python)** with the **Azure Native provider**.


![](architecture.png)

---

## 1. Prerequisites

- Azure subscription
- Azure CLI installed
- Pulumi CLI installed
- Python 3.8+

Verify:
```bash
az version
pulumi version
python --version
```

---

## 2. Authenticate to Azure

Login and set the subscription:
```bash
az account clear
az config set core.enable_broker_on_windows=false
az login
az account set --subscription <SUBSCRIPTION_ID>
```

Pulumi uses Azure CLI credentials automatically.

---

## 3. Create a New Pulumi Project

```bash
mkdir pulumi-azure-vm
cd pulumi-azure-vm
mkdir C:\Users\stefa\Desktop\pulumi-state
pulumi login file://C:/Users/stefa/Desktop/pulumi-state
pulumi new azure-python
```

---

## 4. Generate SSH Key Pair

```powershell
ssh-keygen -t rsa -b 4096 -f $env:USERPROFILE\.ssh\azure_vm
$sshKey = Get-Content $env:USERPROFILE\.ssh\azure_vm.pub
pulumi config set --secret pulumi-azure-vm:ssh_public_key "$sshKey"
pulumi config set location westeurope
```

---

## 5. Define Infrastructure

Edit `__main__.py` with the secured VM configuration including:
- SSH key-based authentication (no passwords)
- Network Security Group (NSG) allowing SSH port 22
- Public IP address for remote access
- Standard_B2s VM size

```python
import pulumi
from pulumi_azure_native import resources, network, compute

config = pulumi.Config()
location = config.get("location") or "westeurope"

# Get SSH public key from config (must be set via pulumi config set)
ssh_public_key = config.require_secret("ssh_public_key")
admin_username = config.get("admin_username") or "azureuser"

# Resource Group
resource_group = resources.ResourceGroup(
    "rg",
    location=location
)

# Virtual Network
vnet = network.VirtualNetwork(
    "vnet",
    resource_group_name=resource_group.name,
    location=location,
    address_space=network.AddressSpaceArgs(
        address_prefixes=["10.0.0.0/16"]
    )
)

# Subnet
subnet = network.Subnet(
    "subnet",
    resource_group_name=resource_group.name,
    virtual_network_name=vnet.name,
    address_prefix="10.0.1.0/24"
)

# Network Security Group (Firewall)
nsg = network.NetworkSecurityGroup(
    "nsg",
    resource_group_name=resource_group.name,
    location=location,
    security_rules=[
        network.SecurityRuleArgs(
            name="AllowSSH",
            priority=1000,
            direction="Inbound",
            access="Allow",
            protocol="Tcp",
            source_port_range="*",
            destination_port_range="22",
            source_address_prefix="*",  # Restrict to your IP for security
            destination_address_prefix="*"
        )
    ]
)

# Public IP Address
public_ip = network.PublicIPAddress(
    "pip",
    resource_group_name=resource_group.name,
    location=location,
    public_ip_allocation_method="Static",
    sku=network.PublicIPAddressSkuArgs(
        name="Standard"
    )
)

# Network Interface
nic = network.NetworkInterface(
    "nic",
    resource_group_name=resource_group.name,
    location=location,
    network_security_group=network.NetworkSecurityGroupArgs(id=nsg.id),
    ip_configurations=[network.NetworkInterfaceIPConfigurationArgs(
        name="ipconfig",
        subnet=network.SubnetArgs(id=subnet.id),
        private_ip_allocation_method="Dynamic",
        public_ip_address=network.PublicIPAddressArgs(id=public_ip.id)
    )]
)

# Virtual Machine
vm = compute.VirtualMachine(
    "vm",
    resource_group_name=resource_group.name,
    location=location,
    hardware_profile=compute.HardwareProfileArgs(
        vm_size="Standard_B2s"
    ),
    network_profile=compute.NetworkProfileArgs(
        network_interfaces=[
            compute.NetworkInterfaceReferenceArgs(
                id=nic.id
            )
        ]
    ),
    os_profile=compute.OSProfileArgs(
        computer_name="pulumi-vm",
        admin_username=admin_username,
        linux_configuration=compute.LinuxConfigurationArgs(
            disable_password_authentication=True,
            ssh=compute.SshConfigurationArgs(
                public_keys=[
                    compute.SshPublicKeyArgs(
                        key_data=ssh_public_key,
                        path=f"/home/{admin_username}/.ssh/authorized_keys"
                    )
                ]
            )
        )
    ),
    storage_profile=compute.StorageProfileArgs(
        os_disk=compute.OSDiskArgs(
            create_option="FromImage",
            name="osdisk",
            managed_disk=compute.ManagedDiskParametersArgs(
                storage_account_type="Premium_LRS"
            )
        ),
        image_reference=compute.ImageReferenceArgs(
            publisher="Canonical",
            offer="ubuntu-24_04-lts",
            sku="server",
            version="latest",
        )
    )
)

pulumi.export("vm_name", vm.name)
pulumi.export("public_ip", public_ip.ip_address)
pulumi.export("ssh_command", pulumi.Output.concat("ssh -i <your_private_key> ", admin_username, "@", public_ip.ip_address))
```

**Security features:**
- SSH key-based authentication (no passwords)
- Network Security Group with SSH firewall rule
- Secrets management for SSH public key
- Standard SKU public IP
- Premium managed disks

---

## 6. Deploy the Stack

```bash
pulumi up
```

Resources created:
- Resource Group
- Virtual Network & Subnet
- Network Security Group (firewall)
- Network Interface
- Public IP Address (Static, Standard SKU)
- Virtual Machine (Ubuntu 24.04 LTS)

---

## 7. Get VM Details

```bash
pulumi stack output public_ip
pulumi stack output ssh_command
```

---

## 8. SSH into the VM

```powershell
# Use your private key to SSH
ssh -i $env:USERPROFILE\.ssh\azure_vm azureuser@<public_ip>
```

---

## 9. Destroy Resources

```bash
pulumi destroy
```

---

## 10. Best Practices

**What we implemented:**
- SSH key-based authentication (no hardcoded passwords)
- Network Security Group for firewall control
- Pulumi Secrets for SSH key storage
- Static public IP for consistent access
- Premium LRS managed disks
- Disable password authentication on Linux

**Security recommendations:**
- Restrict NSG source IP to your IP (change `*` to `YOUR_IP/32`)
- Use Azure Key Vault for secrets in production
- Enable Azure Disk Encryption for disks
- Implement Azure Monitor & Log Analytics
- Use resource locks to prevent accidental deletion
- Enable Azure Security Center

---

## 11. Troubleshooting

**SSH connection timeout:**
- Check NSG allows SSH (port 22) from your IP
- Verify public IP is assigned: `pulumi stack output public_ip`
- Ensure private key has correct permissions

**Image not found error:**
- Verify image reference is correct for your region
- Use: `az vm image list --offer ubuntu --all`

**Quota exceeded:**
- Check Azure subscription limits
- May need to request quota increase in portal

---

## 12. File Structure

```
pulumi-azure-vm/
├── __main__.py              # Infrastructure code
├── Pulumi.yaml              # Project metadata
├── Pulumi.dev.yaml          # Stack configuration with secrets
├── requirements.txt         # Python dependencies
└── venv/                    # Virtual environment
```

---

**Pulumi + Azure Native (Python) provides full Azure API coverage with strong typing and previews.**
