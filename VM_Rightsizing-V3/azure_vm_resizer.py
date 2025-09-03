from azure.identity import DefaultAzureCredential
from azure.mgmt.compute import ComputeManagementClient

def resize_vm(subscription_id: str, resource_group: str, vm_name: str, new_size: str) -> str:
    """Resize an Azure VM to the suggested size"""

    credential = DefaultAzureCredential()
    compute_client = ComputeManagementClient(credential, subscription_id)

    vm = compute_client.virtual_machines.get(resource_group, vm_name)
    vm.hardware_profile.vm_size = new_size

    async_update = compute_client.virtual_machines.begin_create_or_update(resource_group, vm_name, vm)
    async_update.wait()

    return f"VM '{vm_name}' resized to {new_size} in subscription {subscription_id}"
