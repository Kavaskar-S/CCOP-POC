def recommend_vm_size(analysis: dict) -> dict:
    """
    Suggest a VM resize based on CPU/Memory usage patterns.
    """
    current_size = analysis.get("current_vm")

    if analysis["cpu_status"] == "underutilized":
        suggestion = "Standard_B1s"  # Smaller size
        savings = 40
    elif analysis["cpu_status"] == "overutilized":
        suggestion = "Standard_D4s_v3"  # Bigger size
        savings = -50
    else:
        suggestion = current_size
        savings = 0

    return {
        "vm_name": analysis["vm_name"],
        "resource_group": analysis["resource_group"],
        "subscription_id": analysis["subscription_id"],
        "current_vm": current_size,
        "CPU_status": analysis["cpu_status"],
        "suggested_vm": suggestion,
        "estimated_savings_per_month_usd": savings
    }
