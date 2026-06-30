import boto3
import json
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

load_dotenv()

region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

ec2 = boto3.client("ec2", region_name=region)
s3  = boto3.client("s3",  region_name=region)
sns = boto3.client("sns", region_name=region)


# ── 1. Stopped EC2 Instances ──────────────────────────────────────────────────
def find_stopped_ec2():
    print("Scanning stopped EC2 instances...")
    response = ec2.describe_instances(
        Filters=[{"Name": "instance-state-name", "Values": ["stopped"]}]
    )
    instances = []
    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            name = ""
            for tag in instance.get("Tags", []):
                if tag["Key"] == "Name":
                    name = tag["Value"]
            instances.append({
                "Resource":    "EC2 Instance",
                "ID":          instance["InstanceId"],
                "Name":        name,
                "Type":        instance["InstanceType"],
                "State":       instance["State"]["Name"],
                "Launched":    str(instance["LaunchTime"]),
                "Est. Saving": "$10-50/month",
                "Action":      "Terminate if not needed",
            })
    print(f"  Found {len(instances)} stopped EC2 instances")
    return instances


# ── 2. Unattached EBS Volumes ─────────────────────────────────────────────────
def find_unattached_ebs():
    print("Scanning unattached EBS volumes...")
    response = ec2.describe_volumes(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    volumes = []
    for vol in response["Volumes"]:
        name = ""
        for tag in vol.get("Tags", []):
            if tag["Key"] == "Name":
                name = tag["Value"]
        size = vol["Size"]
        cost = round(size * 0.10, 2)
        volumes.append({
            "Resource":    "EBS Volume",
            "ID":          vol["VolumeId"],
            "Name":        name,
            "Type":        vol["VolumeType"],
            "Size (GB)":   size,
            "State":       vol["State"],
            "Created":     str(vol["CreateTime"]),
            "Est. Saving": f"${cost}/month",
            "Action":      "Delete if not needed",
        })
    print(f"  Found {len(volumes)} unattached EBS volumes")
    return volumes


# ── 3. Idle Elastic IPs ───────────────────────────────────────────────────────
def find_idle_elastic_ips():
    print("Scanning idle Elastic IPs...")
    response = ec2.describe_addresses()
    idle_ips = []
    for addr in response["Addresses"]:
        if "AssociationId" not in addr:
            name = ""
            for tag in addr.get("Tags", []):
                if tag["Key"] == "Name":
                    name = tag["Value"]
            idle_ips.append({
                "Resource":    "Elastic IP",
                "ID":          addr.get("AllocationId", ""),
                "Name":        name,
                "IP":          addr.get("PublicIp", ""),
                "State":       "Unassociated",
                "Est. Saving": "$3.6/month",
                "Action":      "Release if not needed",
            })
    print(f"  Found {len(idle_ips)} idle Elastic IPs")
    return idle_ips


# ── 4. Old Snapshots (30+ days) ───────────────────────────────────────────────
def find_old_snapshots():
    print("Scanning old EBS snapshots...")
    account_id = boto3.client("sts").get_caller_identity()["Account"]
    response   = ec2.describe_snapshots(OwnerIds=[account_id])
    old_snaps  = []
    now        = datetime.now(timezone.utc)

    for snap in response["Snapshots"]:
        age_days = (now - snap["StartTime"]).days
        if age_days > 30:
            name = ""
            for tag in snap.get("Tags", []):
                if tag["Key"] == "Name":
                    name = tag["Value"]
            cost = round(snap["VolumeSize"] * 0.05, 2)
            old_snaps.append({
                "Resource":    "EBS Snapshot",
                "ID":          snap["SnapshotId"],
                "Name":        name,
                "Size (GB)":   snap["VolumeSize"],
                "Age (days)":  age_days,
                "Description": snap.get("Description", "")[:50],
                "Est. Saving": f"${cost}/month",
                "Action":      "Delete if not needed",
            })
    print(f"  Found {len(old_snaps)} old snapshots (30+ days)")
    return old_snaps


# ── 5. Unused S3 Buckets ──────────────────────────────────────────────────────
def find_empty_s3_buckets():
    print("Scanning S3 buckets...")
    response = s3.list_buckets()
    empty_buckets = []

    for bucket in response["Buckets"]:
        name = bucket["Name"]
        try:
            objects = s3.list_objects_v2(Bucket=name, MaxKeys=1)
            count   = objects.get("KeyCount", 0)
            if count == 0:
                empty_buckets.append({
                    "Resource":    "S3 Bucket",
                    "ID":          name,
                    "Name":        name,
                    "Objects":     0,
                    "Created":     str(bucket["CreationDate"]),
                    "Est. Saving": "$0 (but cleanup recommended)",
                    "Action":      "Delete if not needed",
                })
        except Exception:
            pass

    print(f"  Found {len(empty_buckets)} empty S3 buckets")
    return empty_buckets


# ── 6. Generate Report ────────────────────────────────────────────────────────
def generate_report(all_findings):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    os.makedirs("reports", exist_ok=True)
    filepath = f"reports/cost-report-{timestamp}.json"

    report = {
        "generated_at":  datetime.now().isoformat(),
        "region":        region,
        "total_findings": len(all_findings),
        "findings":      all_findings,
    }

    with open(filepath, "w") as f:
        json.dump(report, f, indent=2, default=str)

    print(f"\nReport saved: {filepath}")
    return filepath, report


# ── 7. Print Summary ──────────────────────────────────────────────────────────
def print_summary(all_findings):
    print("\n" + "="*60)
    print("AWS COST OPTIMIZATION REPORT")
    print("="*60)

    types = {}
    for f in all_findings:
        t = f["Resource"]
        types[t] = types.get(t, 0) + 1

    if not types:
        print(" No waste found! Your AWS account is clean.")
    else:
        print(f"  Total wasteful resources found: {len(all_findings)}\n")
        for resource_type, count in types.items():
            print(f"  {resource_type:<20} → {count} found")

    print("="*60)


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("\n  AWS Cost Optimizer starting...\n")
    print(f"Region: {region}")
    print("-" * 40)

    all_findings = []
    all_findings += find_stopped_ec2()
    all_findings += find_unattached_ebs()
    all_findings += find_idle_elastic_ips()
    all_findings += find_old_snapshots()
    all_findings += find_empty_s3_buckets()

    print_summary(all_findings)
    filepath, report = generate_report(all_findings)

    print(f"\n Scan complete!")
    print(f" Report: {filepath}")
    print(f" Total findings: {report['total_findings']}")


if __name__ == "__main__":
    main()