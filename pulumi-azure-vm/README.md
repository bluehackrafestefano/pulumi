 # Azure Virtual Machine with Pulumi

A Pulumi template for provisioning an Azure Virtual Machine with networking infrastructure using the Azure Native provider with Python.

 ## Overview

 This template demonstrates:

 - Provider: `pulumi-azure-native`
 - Resources:
   - `azure-native:resources:ResourceGroup` — a new resource group
   - `azure-native:network:VirtualNetwork` — a virtual network
   - `azure-native:network:Subnet` — a subnet within the virtual network
   - `azure-native:network:NetworkSecurityGroup` — a network security group with SSH access
   - `azure-native:network:PublicIPAddress` — a static public IP address
   - `azure-native:network:NetworkInterface` — a network interface attached to the subnet
   - `azure-native:compute:VirtualMachine` — an Ubuntu 24.04 LTS virtual machine with SSH key authentication
 - Outputs:
   - `vm_name` — the name of the virtual machine
   - `public_ip` — the public IP address of the VM
   - `ssh_command` — the SSH command to connect to the VM

 Use this template as a starting point to provision and manage Azure VMs with Pulumi.

 ## Prerequisites

 - An Azure subscription with sufficient permissions
 - Azure CLI installed and authenticated (`az login`)
 - Python 3.7 or later

 ## Usage

 1. Create a new project from this template:

    ```bash
    pulumi new azure-python
    ```

 2. When prompted, enter your project name, description, and Azure location. The default `azure-native:location` is `WestUS2`.

 3. Deploy the stack:

    ```bash
    pulumi up
    ```

 ## Project Layout

 ```plaintext
 .
 ├── __main__.py        # Pulumi program defining your infrastructure
 ├── Pulumi.yaml        # Project settings and template metadata
 └── requirements.txt   # Python dependencies (Pulumi SDK and provider)
 ```

 ## Configuration

 This template exposes the following configuration variables:

 - `location` — Azure region to deploy resources. Defaults to `westeurope`.
 - `admin_username` — the administrator username for the VM. Defaults to `azureuser`.
 - `ssh_public_key` — **(required secret)** your SSH public key for authentication.

 Set or override them with:

 ```bash
 pulumi config set location eastus
 pulumi config set admin_username myusername
 pulumi config set --secret ssh_public_key "$(cat ~/.ssh/id_rsa.pub)"
 ```

 ## Outputs

 After deployment, the following outputs are available:

 - `vm_name` — the name of the virtual machine
 - `public_ip` — the public IP address of the VM
 - `ssh_command` — the SSH command to connect to the VM

 Retrieve them with:

 ```bash
 pulumi stack output vm_name
 pulumi stack output public_ip
 pulumi stack output ssh_command
 ```to provision an Azure VM with infrastructure-as-code using Pulumi
 - You're learning infrastructure-as-code patterns on Azure
 - You need a template for setting up VMs with networking and SSH access

 ## Next Steps

 - Customize the VM size (`Standard_D4s_v3`) and OS image as needed
 - Restrict SSH access in the Network Security Group by specifying your IP instead of `*`
 - Add additional security features (e.g., Azure Bastion, Key Vault integration)
 - Explore the `pulumi-azure-native` documentation for available services
 - Create multiple stacks for development, staging, and production environments

 - Customize resource names and add more Azure services (e.g., Virtual Networks, Key Vault)
 - Explore the `pulumi-azure-native` documentation for available services
 - Migrate this template into a larger multi-stack setup

 ## Getting Help

 - Pulumi Documentation: https://www.pulumi.com/docs/
 - Azure Native Provider Reference: https://www.pulumi.com/registry/packages/azure-native/
 - Community Support: https://pulumi.com/community/