import argparse
import logging
from azure_vm_manager import get_all_vms
from azure.identity import DefaultAzureCredential
from azure.mgmt.compute import ComputeManagementClient

import logging

# Keep your setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress noisy logs from Azure SDK + urllib3
logging.getLogger("azure").setLevel(logging.WARNING)
logging.getLogger("azure.core").setLevel(logging.WARNING)
logging.getLogger("azure.identity").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)



def get_vm_metrics(params: dict) -> dict:
    from azure_monitor_data import fetch_vm_metrics
    return fetch_vm_metrics(
        params["vm_name"],
        params["resource_group"],
        params["subscription_id"],
        params["location"],
        params["vm_size"]
        
    )


def analyze_vm_metrics(metrics: dict) -> dict:
    from vm_analyzer import analyze_usage
    return analyze_usage(metrics)


def suggest_vm_resize(analysis: dict) -> dict:
    from recommender import recommend_vm_size
    return recommend_vm_size(analysis)


def execute_resize(actions: list) -> str:
    from azure_vm_resizer import resize_vm
    from feedback_handler import print_vm_details
    
    resize_results = []

    #------before executing resize, print all the details of the VMs
    for action in actions:
        vm_name = action.get("vm_name")
        rg = action.get("resource_group")
        subscription_id = action.get("subscription_id")
        suggested = action.get("suggested_vm")
        current_status = action.get("CPU_status")
        current_size = action.get("current_vm")
        savings = action.get("estimated_savings_per_month_usd", 0)

        print_vm_details(
        vm_name=vm_name,
        rg=rg,
        current_size=current_size,
        current_status=current_status,
        suggested=suggested,
        savings=savings)


    #------execute resize based on user approval for underutilized VMs
    underutilized_vms = [
    vm for vm in actions if vm.get('CPU_status') == 'underutilized'
    ]

    if underutilized_vms:

        choice = input("Do you want to resize? (y/n): ").strip().lower()

        if choice == 'y':
            vm_name_input = input("Which VM do you want to resize? Enter the VM name: ").strip()

            # find the VM in the list
            selected_vm = next((vm for vm in underutilized_vms if vm.get('vm_name') == vm_name_input), None)

            if selected_vm:
                subscription_id = selected_vm.get('subscription_id')
                rg = selected_vm.get('resource_group')
                suggested = selected_vm.get('suggested_vm')

                #resize = resize_vm(subscription_id, rg, vm_name_input, suggested)
                #resize_results.append(resize)
                logger.info(f"Resize executed for VM '{vm_name_input}' to size '{suggested}'.")
            else:
                logger.warning(f"No matching underutilized VM found with name '{vm_name_input}'.")
        else:
            logger.info("Resize skipped — user chose not to resize.")
    else:
        logger.info("No underutilized VMs available for resize.")

    return "\n".join(resize_results) if resize_results else "No resize actions were executed."


def vm_details(subscription_id: str = None, resource_group: str = None):
    """Run optimization across all or a single subscription/RG"""

    vms = []

    if subscription_id and resource_group:
        logger.info(f"Fetching VMs from subscription {subscription_id}, resource group {resource_group}...")
        credential = DefaultAzureCredential()
        compute_client = ComputeManagementClient(credential, subscription_id)

        for vm in compute_client.virtual_machines.list(resource_group):
            vms.append({
                "name": vm.name,
                "resource_group": resource_group,
                "subscription_id": subscription_id,
                "location": vm.location,
                "current_size": vm.hardware_profile.vm_size
            })

    elif subscription_id:
        logger.info(f"Fetching VMs from subscription {subscription_id}...")
        credential = DefaultAzureCredential()
        compute_client = ComputeManagementClient(credential, subscription_id)

        for vm in compute_client.virtual_machines.list_all():
            rg = vm.id.split("/")[4]
            vms.append({
                "name": vm.name,
                "resource_group": rg,
                "subscription_id": subscription_id,
                "location": vm.location,
                "current_size": vm.hardware_profile.vm_size
            })

    else:
        logger.info("Fetching VMs across ALL subscriptions...")
        vms = get_all_vms()

    return vms

def vm_rightsizing(subscription_id: str = None, resource_group: str = None):

    vms = vm_details(subscription_id, resource_group)

    sugg_list = [] #list to hold all the suggestions for VMs

    for vm in vms:
        vm_name = vm["name"]
        rg = vm["resource_group"]
        sub = vm["subscription_id"]
        location = vm["location"]
        current_size = vm["current_size"]   

        logger.info(f"\n Starting optimization for: {vm_name} in {rg} ({sub})")

        try:
            metrics = get_vm_metrics({
                "vm_name": vm_name,
                "resource_group": rg,
                "subscription_id": sub,
                "location": location,
                "vm_size": current_size
            })
            logger.info(f"Metrics collected for {vm_name}: {metrics}")

            analysis = analyze_vm_metrics(metrics)
            logger.info(f"Analysis for {vm_name}: {analysis}")

            suggestion = suggest_vm_resize(analysis)
            logger.info(f"Suggestion for {vm_name}: {suggestion}")
            sugg_list.append(suggestion) #adds all the suggestions to a list to get the list of VMs

        except Exception as e:
            logger.error(f"Error processing VM {vm_name}: {str(e)}")

    result = execute_resize(sugg_list)
    logger.info(f"{result}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Azure VM Rightsizer Tool")
    parser.add_argument(
        "--subscription-id",
        type=str,
        help="Run rightsizing only for this subscription ID."
    )
    parser.add_argument(
        "--resource-group",
        type=str,
        help="Run rightsizing only for this resource group (requires --subscription-id)."
    )
    args = parser.parse_args()

    vm_rightsizing(
        subscription_id=args.subscription_id,
        resource_group=args.resource_group
    )
