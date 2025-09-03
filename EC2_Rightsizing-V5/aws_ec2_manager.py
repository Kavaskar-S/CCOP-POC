import boto3

def list_regions():
    ec2 = boto3.client("ec2", region_name="us-east-1")
    regions = [r["RegionName"] for r in ec2.describe_regions(AllRegions=True)["Regions"] if r.get("OptInStatus") in (None, "opt-in-not-required", "opted-in")]
    return sorted(regions)

def get_instances(region: str):
    ec2 = boto3.client("ec2", region_name=region)
    paginator = ec2.get_paginator("describe_instances")
    result = []
    for page in paginator.paginate():
        for r in page.get("Reservations", []):
            for i in r.get("Instances", []):
                # Skip terminated
                if i.get("State", {}).get("Name") in {"terminated"}:
                    continue
                result.append({
                    "InstanceId": i["InstanceId"],
                    "Region": region,
                    "InstanceType": i.get("InstanceType"),
                    "State": i.get("State", {}).get("Name"),
                    "LaunchTime": i.get("LaunchTime"),
                    "AZ": i.get("Placement", {}).get("AvailabilityZone"),
                    "Tags": {t["Key"]: t["Value"] for t in i.get("Tags", [])} if i.get("Tags") else {},
                })
    return result

def get_all_instances(regions: list[str] | None = None):
    if not regions:
        regions = list_regions()
    all_instances = []
    for region in regions:
        try:
            all_instances.extend(get_instances(region))
        except Exception as e:
            # Region might be disabled/not permitted
            print(f"[WARN] Skipping region {region}: {e}")
    return all_instances
