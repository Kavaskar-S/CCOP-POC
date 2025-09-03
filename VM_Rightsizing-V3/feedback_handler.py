def print_vm_details(vm_name, rg, current_size, current_status, suggested, savings) -> dict:
    """
    Show all VMs with metrics, then ask for approval for each VM individually.
    Returns a dict of {vm_name: approved (True/False)}.
    """
    # print("\n================ VM Rightsizing Summary ================")
    print(f"\nVM: {vm_name}")
    print(f"Resource Group: {rg}")
    print(f"Current Size: {current_size}")
    print(f"CPU Status: {current_status}")
    print(f"Suggested Size: {suggested}")
    print(f"Estimated Monthly Savings: ${savings}")
    print("\n=======================================================\n")


