# Simple instance-type step map (same family scale up/down by 1 step)
# Extend as needed
FAMILY_ORDER = {
    # common general purpose (older/newer gen)
    "t2": ["t2.nano","t2.micro","t2.small","t2.medium","t2.large","t2.xlarge","t2.2xlarge"],
    "t3": ["t3.nano","t3.micro","t3.small","t3.medium","t3.large","t3.xlarge","t3.2xlarge"],
    "t3a": ["t3a.nano","t3a.micro","t3a.small","t3a.medium","t3a.large","t3a.xlarge","t3a.2xlarge"],
    "t4g": ["t4g.nano","t4g.micro","t4g.small","t4g.medium","t4g.large","t4g.xlarge","t4g.2xlarge"],

    "m5": ["m5.large","m5.xlarge","m5.2xlarge","m5.4xlarge","m5.8xlarge","m5.12xlarge","m5.16xlarge","m5.24xlarge","m5.48xlarge"],
    "m5a": ["m5a.large","m5a.xlarge","m5a.2xlarge","m5a.4xlarge","m5a.8xlarge","m5a.12xlarge","m5a.16xlarge","m5a.24xlarge"],
    "m6i": ["m6i.large","m6i.xlarge","m6i.2xlarge","m6i.4xlarge","m6i.8xlarge","m6i.12xlarge","m6i.16xlarge","m6i.24xlarge","m6i.32xlarge"],

    "c5": ["c5.large","c5.xlarge","c5.2xlarge","c5.4xlarge","c5.9xlarge","c5.12xlarge","c5.18xlarge","c5.24xlarge"],
    "c6i": ["c6i.large","c6i.xlarge","c6i.2xlarge","c6i.4xlarge","c6i.8xlarge","c6i.12xlarge","c6i.16xlarge","c6i.24xlarge","c6i.32xlarge"],

    "r5": ["r5.large","r5.xlarge","r5.2xlarge","r5.4xlarge","r5.8xlarge","r5.12xlarge","r5.16xlarge","r5.24xlarge"],
    "r6i": ["r6i.large","r6i.xlarge","r6i.2xlarge","r6i.4xlarge","r6i.8xlarge","r6i.12xlarge","r6i.16xlarge","r6i.24xlarge","r6i.32xlarge"],
}

def classify(cpu_avg: float, low=10.0, high=70.0):
    if cpu_avg < low:
        return "underutilized"
    if cpu_avg > high:
        return "overutilized"
    return "balanced"

def suggest_type(current_type: str, status: str) -> str | None:
    # Keep same family if possible
    family = current_type.split(".")[0] if "." in current_type else current_type
    order = FAMILY_ORDER.get(family)
    if not order or current_type not in order:
        # Fallback: no suggestion
        return None
    idx = order.index(current_type)
    if status == "underutilized" and idx > 0:
        return order[idx - 1]
    if status == "overutilized" and idx < len(order) - 1:
        return order[idx + 1]
    return None
