def analyze_usage(metrics: dict) -> dict:
    """Analyze VM metrics to determine utilization status"""

    cpu = metrics.get("avg_cpu", 0)
    memory = metrics.get("avg_memory", 0)

    if cpu < 1:
        cpu_status = "underutilized"
    elif cpu > 1:
        cpu_status = "overutilized"
    else:
        cpu_status = "normal"

    return {
        "vm_name": metrics["vm_name"],
        "resource_group": metrics["resource_group"],
        "subscription_id": metrics["subscription_id"],
        "avg_cpu": cpu,
        "avg_memory": memory,
        "cpu_status": cpu_status,
        "current_vm": metrics.get("current_vm")
    }
