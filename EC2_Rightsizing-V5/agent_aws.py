import argparse
import json
import os
from datetime import datetime, timezone

from aws_ec2_manager import get_all_instances
from aws_cloudwatch_data import fetch_cpu_avg
from aws_recommender import classify, suggest_type
from aws_ec2_resizer import resize_instance

APPROVALS_LOG = "approvals_log.jsonl"

def log_action(record: dict):
    record = dict(record)
    record["ts"] = datetime.now(timezone.utc).isoformat()
    with open(APPROVALS_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

def prompt_approval(prompt: str) -> bool:
    if os.getenv("AUTO_APPROVE"):
        return True
    ans = input(f"{prompt} [y/N]: ").strip().lower()
    return ans in {"y", "yes"}

def main():
    parser = argparse.ArgumentParser(description="AWS EC2 rightsizing orchestrator")
    parser.add_argument("--region", help="Limit to a single AWS region (e.g. ap-south-1)")
    parser.add_argument("--lookback-hours", type=int, default=24, help="CloudWatch lookback window")
    parser.add_argument("--low", type=float, default=10.0, help="Underutilized CPU threshold (avg < low)")
    parser.add_argument("--high", type=float, default=70.0, help="Overutilized CPU threshold (avg > high)")
    parser.add_argument("--dry-run", action="store_true", help="Only show suggestions; do not resize")
    args = parser.parse_args()

    regions = [args.region] if args.region else None
    instances = get_all_instances(regions)

    print(f"\nCollected {len(instances)} EC2 instances\n")
    results = []

    # Phase 1: Collect metrics & show summary
    for ins in instances:
        instance_id = ins["InstanceId"]
        region = ins["Region"]
        itype = ins.get("InstanceType", "unknown")
        cpu_avg = fetch_cpu_avg(instance_id, region, lookback_hours=args.lookback_hours)

        status = classify(cpu_avg, low=args.low, high=args.high)
        suggestion = suggest_type(itype, status)

        result = {
            "instance_id": instance_id,
            "region": region,
            "current_type": itype,
            "cpu_avg": cpu_avg,
            "status": status,
            "suggested_type": suggestion,
            "state": ins.get("State"),
            "tags": ins.get("Tags", {}),
        }
        results.append(result)

        # Print summary row
        print("-" * 80)
        print(f"Instance: {instance_id} | Region: {region} | Type: {itype} | State: {result['state']}")
        print(f"CPU avg ({args.lookback_hours}h): {cpu_avg:.2f}% => {status}")
        print(f"Suggested type: {suggestion if suggestion else 'None'}")
        print(f"Tags: {result['tags']}")

    # Phase 2: Approval loop only for under/over-utilized with suggestions
    print("\n--- Approval Phase ---\n")

    # Collect only underutilized instances
    underutilized_instances = [r for r in results if r["status"] == "underutilized" and r["suggested_type"]]

    if underutilized_instances:

        choice = input("Do you want to resize? (y/n): ").strip().lower()

        if choice == 'y':
            instance_id_input = input("Which instance do you want to resize? Enter the Instance ID: ").strip()

            # Find selected instance
            selected = next((r for r in underutilized_instances if r["instance_id"] == instance_id_input), None)

            if selected:
                try:
                    msg = resize_instance(selected["instance_id"], selected["region"], selected["suggested_type"])
                    print(f"[OK] {msg}")
                    selected["result"] = "resized"
                    selected["new_type"] = selected["suggested_type"]
                except Exception as e:
                    print(f"[ERROR] Resize failed: {e}")
                    selected["result"] = "error"
                    selected["error"] = str(e)
            else:
                print(f"[WARN] No matching underutilized instance found with ID '{instance_id_input}'.")
        else:
            print("[SKIP] Resize skipped — user chose not to resize.")
    else:
        print("No underutilized EC2 instances available for resize.")

        log_action()

    print("\nDone. Approvals log stored in approvals_log.jsonl\n")

if __name__ == "__main__":
    main()
