from azure.identity import DefaultAzureCredential
from azure.monitor.query import MetricsQueryClient
from azure.mgmt.compute import ComputeManagementClient
import logging
import datetime

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

LOOKBACK_PERIOD_HOURS = 72

def fetch_vm_metrics(vm_name: str, resource_group: str, subscription_id: str, location: str, vm_size: str) -> dict:

    """
    Fetch CPU metrics for a VM from Azure Monitor 
    and also return the current VM size (SKU).
    """
    credential = DefaultAzureCredential()

    # --- Initialize clients ---
    compute_client = ComputeManagementClient(credential, subscription_id)
    metrics_client = MetricsQueryClient(credential)

    # --- Build correct resource ID ---
    resource_id = (
        f"/subscriptions/{subscription_id}/resourceGroups/{resource_group}/"
        f"providers/Microsoft.Compute/virtualMachines/{vm_name}"
    )

    logger.info(f"Querying metrics for VM: {vm_name} in {resource_group} ({location})")

    # --- Build timespan (last 24h by default) ---
    end_time = datetime.datetime.utcnow()
    start_time = end_time - datetime.timedelta(hours=LOOKBACK_PERIOD_HOURS)

    # --- Query CPU metrics ---
    response = metrics_client.query_resource(
        resource_id,
        metric_names=["Percentage CPU"],
        timespan=(start_time, end_time),
        aggregations=["Average"]
    )

    cpu_avg = 0
    if response.metrics:
        cpu_metric = response.metrics[0]
        if cpu_metric.timeseries and cpu_metric.timeseries[0].data:
            cpu_values = [p.average for p in cpu_metric.timeseries[0].data if p.average is not None]
            if cpu_values:
                cpu_avg = sum(cpu_values) / len(cpu_values)

    # --- Get VM size (SKU) ---
    vm = compute_client.virtual_machines.get(resource_group, vm_name)
    vm_size = vm.hardware_profile.vm_size if vm.hardware_profile else "Unknown"

    return {
        "vm_name": vm_name,
        "location": location,
        "resource_group": resource_group,
        "subscription_id": subscription_id,
        "cpu_avg": cpu_avg,
        "memory_avg": 0,   # placeholder (Log Analytics needed)
        "current_vm": vm_size
    }
