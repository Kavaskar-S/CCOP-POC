from azure.identity import DefaultAzureCredential, AzureAuthorityHosts
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.resource import SubscriptionClient

# Authenticate using DefaultAzureCredential
credential = DefaultAzureCredential()

def get_all_vms():
    """
    Get all VMs across all subscriptions with their name, location, resource group, and size.
    """
    subscription_client = SubscriptionClient(credential)

    all_vms = []

    for sub in subscription_client.subscriptions.list():
        sub_id = sub.subscription_id
        compute_client = ComputeManagementClient(credential, sub_id)

        print(f"Fetching VMs from subscription: {sub.display_name} ({sub_id})")


        # List all VMs in this subscription
        for vm in compute_client.virtual_machines.list_all():
            all_vms.append({
                "name": vm.name,
                "location": vm.location,
                "subscription_id": sub_id,
                "resource_group": vm.id.split("/")[4],  # extract RG name from ID
                "current_size": vm.hardware_profile.vm_size if vm.hardware_profile else "Unknown"
            })

    return all_vms


if __name__ == "__main__":
    vms = get_all_vms()
    print("\nSummary of VMs collected:")
    for vm in vms:
        print(vm)
