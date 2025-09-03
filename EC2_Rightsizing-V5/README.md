# AWS EC2 Rightsizing PoC (Python)

This project mirrors your Azure VM rightsizing flow, but for AWS EC2.

## What it does
1. Enumerates **all EC2 instances across all AWS regions** (or a specific `--region`).
2. Pulls recent **CPUUtilization** metrics from **CloudWatch**.
3. Classifies instances as **underutilized** (default avg < 10%) or **overutilized** (default avg > 70%).
4. Suggests a **new instance type** (1-step smaller or larger within the same family by default).
5. Prompts for **approval** before resizing (interactive) and **logs approvals**.
6. If approved, **stops the instance**, **modifies** the instance type, and **starts** it again.

> Note: Memory metrics require CloudWatch Agent; this PoC uses CPUUtilization by default.

## Requirements
- Python 3.9+
- `boto3` (see `requirements.txt`)
- AWS credentials configured (via `aws configure` or env vars/roles)
  - The IAM principal should allow `ec2:Describe*`, `ec2:StopInstances`, `ec2:StartInstances`, `ec2:ModifyInstanceAttribute`, and `cloudwatch:GetMetricStatistics` or `cloudwatch:GetMetricData`.

## Quick start
```bash
pip install -r requirements.txt

# List and get suggestions across all regions (no changes made)
python agent_aws.py --dry-run

# Target a single region
python agent_aws.py --region ap-south-1 --dry-run

# Apply changes with interactive approvals
python agent_aws.py --region ap-south-1

# Auto-approve all suggestions (use with caution)
AUTO_APPROVE=1 python agent_aws.py --region ap-south-1
```

## Files
- `agent_aws.py` – orchestrator (like your `agent.py`)
- `aws_ec2_manager.py` – lists instances across regions
- `aws_cloudwatch_data.py` – fetches CPU metrics
- `aws_recommender.py` – classifies and suggests new type
- `aws_ec2_resizer.py` – applies the resize (stop/modify/start)
- `approvals_log.jsonl` – append-only log of approvals/denials

## Safety and gotchas
- **Resizing requires a stop/start** and will cause downtime.
- **Instance store volumes** (ephemeral) are lost on stop; ensure the workload can tolerate this.
- Some instance families don’t have direct smaller/larger steps; the recommender has fallbacks.
- If you use **Auto Scaling Groups**, resize the **Launch Template/Config** instead of a single instance (not covered in this PoC).
- **Savings estimates** are rough and use **on-demand** price mappings (optional placeholder). Integrate AWS Pricing API for accuracy if needed.
