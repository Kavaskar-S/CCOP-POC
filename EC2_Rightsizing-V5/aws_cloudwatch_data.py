import boto3
from datetime import datetime, timedelta, timezone

# Returns average CPUUtilization over the last lookback_hours
def fetch_cpu_avg(instance_id: str, region: str, lookback_hours: int = 24, period_sec: int = 300) -> float:
    cw = boto3.client("cloudwatch", region_name=region)
    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=lookback_hours)

    resp = cw.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
        StartTime=start,
        EndTime=end,
        Period=period_sec,
        Statistics=["Average"]
    )
    datapoints = resp.get("Datapoints", [])
    if not datapoints:
        return 0.0
    # Average of averages
    return sum(dp["Average"] for dp in datapoints) / len(datapoints)
