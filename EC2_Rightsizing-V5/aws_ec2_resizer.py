import boto3
import time

def resize_instance(instance_id: str, region: str, new_type: str):
    ec2 = boto3.client("ec2", region_name=region)

    # Stop instance if running
    desc = ec2.describe_instances(InstanceIds=[instance_id])
    state = desc["Reservations"][0]["Instances"][0]["State"]["Name"]
    if state == "running":
        ec2.stop_instances(InstanceIds=[instance_id])
        waiter = ec2.get_waiter("instance_stopped")
        waiter.wait(InstanceIds=[instance_id])

    # Modify instance type
    ec2.modify_instance_attribute(InstanceId=instance_id, InstanceType={"Value": new_type})

    # Start instance
    ec2.start_instances(InstanceIds=[instance_id])
    waiter2 = ec2.get_waiter("instance_running")
    waiter2.wait(InstanceIds=[instance_id])

    return f"Instance {instance_id} in {region} resized to {new_type}"
