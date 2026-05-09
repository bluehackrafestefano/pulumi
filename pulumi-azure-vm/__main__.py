"""Pulumi program to provision an Azure Virtual Machine.

This script defines the resource group, virtual network, subnet, network security group,
public IP, network interface, and the virtual machine itself. It also exports useful
outputs such as the VM name, public IP address, and an SSH command for connecting to the VM.
"""
# Reordered imports to satisfy pylint import-order rule
from pulumi_azure_native import resources, network, compute
import pulumi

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

# Network Security Group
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
            source_address_prefix="*",  # Restrict this to your IP: "YOUR_IP/32"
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
        vm_size="Standard_D8s_v3"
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
# Export SSH command using f-string for readability
ssh_cmd = f"ssh -i <your_private_key> {admin_username}@{public_ip.ip_address}"
pulumi.export("ssh_command", ssh_cmd)
