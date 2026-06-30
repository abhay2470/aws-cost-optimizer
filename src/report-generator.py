import json
import os
from datetime import datetime


def generate_html_report(json_filepath):
    with open(json_filepath, "r") as f:
        report = json.load(f)

    findings = report["findings"]
    total    = report["total_findings"]
    region   = report["region"]
    gen_time = report["generated_at"]

    # Group by resource type
    groups = {}
    for f in findings:
        t = f["Resource"]
        if t not in groups:
            groups[t] = []
        groups[t].append(f)

    # Count by type
    ec2_count  = len(groups.get("EC2 Instance", []))
    ebs_count  = len(groups.get("EBS Volume", []))
    eip_count  = len(groups.get("Elastic IP", []))
    snap_count = len(groups.get("EBS Snapshot", []))
    s3_count   = len(groups.get("S3 Bucket", []))

    # Build rows
    def build_rows(items, keys):
        rows = ""
        for item in items:
            rows += "<tr>"
            for k in keys:
                val = item.get(k, "—")
                if k == "Est. Saving":
                    rows += f'<td class="saving">{val}</td>'
                elif k == "Action":
                    rows += f'<td class="action">{val}</td>'
                else:
                    rows += f"<td>{val}</td>"
            rows += "</tr>"
        return rows

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AWS Cost Optimization Report</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f1117; color: #e6e6e6; }}
  .header {{ background: linear-gradient(135deg, #1a1f36 0%, #0d1117 100%); padding: 40px; border-bottom: 1px solid #30363d; }}
  .header h1 {{ font-size: 28px; color: #fff; margin-bottom: 8px; }}
  .header p {{ color: #8b949e; font-size: 14px; }}
  .aws-badge {{ display: inline-block; background: #ff9900; color: #000; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; margin-bottom: 16px; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 32px 40px; }}
  .stats {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 40px; }}
  .stat-card {{ background: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 20px; text-align: center; }}
  .stat-card .number {{ font-size: 36px; font-weight: 700; color: #f85149; }}
  .stat-card .number.green {{ color: #3fb950; }}
  .stat-card .number.yellow {{ color: #d29922; }}
  .stat-card .label {{ font-size: 12px; color: #8b949e; margin-top: 4px; }}
  .section {{ margin-bottom: 32px; }}
  .section h2 {{ font-size: 18px; color: #fff; margin-bottom: 16px; padding-bottom: 8px; border-bottom: 1px solid #30363d; }}
  .section h2 span {{ background: #f85149; color: #fff; font-size: 12px; padding: 2px 8px; border-radius: 20px; margin-left: 8px; vertical-align: middle; }}
  table {{ width: 100%; border-collapse: collapse; background: #161b22; border-radius: 12px; overflow: hidden; border: 1px solid #30363d; }}
  th {{ background: #1f2937; padding: 12px 16px; text-align: left; font-size: 12px; color: #8b949e; text-transform: uppercase; letter-spacing: 0.05em; }}
  td {{ padding: 12px 16px; font-size: 13px; border-top: 1px solid #21262d; }}
  tr:hover td {{ background: #1c2128; }}
  .saving {{ color: #f85149; font-weight: 600; }}
  .action {{ color: #d29922; }}
  .empty {{ text-align: center; padding: 40px; color: #3fb950; font-size: 14px; }}
  .footer {{ text-align: center; padding: 32px; color: #8b949e; font-size: 12px; border-top: 1px solid #30363d; margin-top: 40px; }}
  .total-saving {{ background: #161b22; border: 1px solid #f85149; border-radius: 12px; padding: 20px 32px; margin-bottom: 32px; display: flex; align-items: center; justify-content: space-between; }}
  .total-saving h3 {{ color: #8b949e; font-size: 14px; }}
  .total-saving .amount {{ color: #f85149; font-size: 32px; font-weight: 700; }}
</style>
</head>
<body>

<div class="header">
  <div style="max-width:1200px; margin:0 auto;">
    <div class="aws-badge"> AWS Cost Optimizer</div>
    <h1>Cost Optimization Report</h1>
    <p>Region: <strong>{region}</strong> &nbsp;|&nbsp; Generated: {gen_time[:19].replace('T', ' ')} &nbsp;|&nbsp; Total Findings: <strong>{total}</strong></p>
  </div>
</div>

<div class="container">

  <div class="stats">
    <div class="stat-card">
      <div class="number {'red' if ec2_count > 0 else 'green'}">{ec2_count}</div>
      <div class="label">Stopped EC2</div>
    </div>
    <div class="stat-card">
      <div class="number {'red' if ebs_count > 0 else 'green'}">{ebs_count}</div>
      <div class="label">Unused EBS</div>
    </div>
    <div class="stat-card">
      <div class="number {'red' if eip_count > 0 else 'green'}">{eip_count}</div>
      <div class="label">Idle Elastic IPs</div>
    </div>
    <div class="stat-card">
      <div class="number {'red' if snap_count > 0 else 'green'}">{snap_count}</div>
      <div class="label">Old Snapshots</div>
    </div>
    <div class="stat-card">
      <div class="number {'red' if s3_count > 0 else 'green'}">{s3_count}</div>
      <div class="label">Empty S3 Buckets</div>
    </div>
  </div>

  <div class="total-saving">
    <div>
      <h3>Estimated Monthly Waste</h3>
      <p style="color:#8b949e; font-size:12px; margin-top:4px;">Based on {total} wasteful resources found</p>
    </div>
    <div class="amount">~${ec2_count * 15 + eip_count * 4 + snap_count * 2}/month</div>
  </div>

  <!-- EC2 -->
  <div class="section">
    <h2>Stopped EC2 Instances <span>{ec2_count}</span></h2>
    {'<table><thead><tr><th>Instance ID</th><th>Name</th><th>Type</th><th>State</th><th>Launched</th><th>Est. Saving</th><th>Action</th></tr></thead><tbody>' + build_rows(groups.get("EC2 Instance", []), ["ID","Name","Type","State","Launched","Est. Saving","Action"]) + '</tbody></table>' if ec2_count > 0 else '<div class="empty">✅ No stopped EC2 instances found</div>'}
  </div>

  <!-- EBS -->
  <div class="section">
    <h2>Unattached EBS Volumes <span>{ebs_count}</span></h2>
    {'<table><thead><tr><th>Volume ID</th><th>Name</th><th>Type</th><th>Size (GB)</th><th>Est. Saving</th><th>Action</th></tr></thead><tbody>' + build_rows(groups.get("EBS Volume", []), ["ID","Name","Type","Size (GB)","Est. Saving","Action"]) + '</tbody></table>' if ebs_count > 0 else '<div class="empty">✅ No unattached EBS volumes found</div>'}
  </div>

  <!-- Elastic IPs -->
  <div class="section">
    <h2>Idle Elastic IPs <span>{eip_count}</span></h2>
    {'<table><thead><tr><th>Allocation ID</th><th>Name</th><th>IP Address</th><th>State</th><th>Est. Saving</th><th>Action</th></tr></thead><tbody>' + build_rows(groups.get("Elastic IP", []), ["ID","Name","IP","State","Est. Saving","Action"]) + '</tbody></table>' if eip_count > 0 else '<div class="empty">✅ No idle Elastic IPs found</div>'}
  </div>

  <!-- Snapshots -->
  <div class="section">
    <h2>Old EBS Snapshots (30+ days) <span>{snap_count}</span></h2>
    {'<table><thead><tr><th>Snapshot ID</th><th>Name</th><th>Size (GB)</th><th>Age (days)</th><th>Est. Saving</th><th>Action</th></tr></thead><tbody>' + build_rows(groups.get("EBS Snapshot", []), ["ID","Name","Size (GB)","Age (days)","Est. Saving","Action"]) + '</tbody></table>' if snap_count > 0 else '<div class="empty">✅ No old snapshots found</div>'}
  </div>

  <!-- S3 -->
  <div class="section">
    <h2>Empty S3 Buckets <span>{s3_count}</span></h2>
    {'<table><thead><tr><th>Bucket Name</th><th>Objects</th><th>Created</th><th>Action</th></tr></thead><tbody>' + build_rows(groups.get("S3 Bucket", []), ["Name","Objects","Created","Action"]) + '</tbody></table>' if s3_count > 0 else '<div class="empty">✅ No empty S3 buckets found</div>'}
  </div>

</div>

<div class="footer">
  AWS Cost Optimizer &nbsp;|&nbsp; Generated at {gen_time[:19].replace('T',' ')} &nbsp;|&nbsp; Region: {region}
</div>

</body>
</html>"""

    # Save HTML
    os.makedirs("reports", exist_ok=True)
    timestamp    = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    html_path    = f"reports/cost-report-{timestamp}.html"
    with open(html_path, "w", encoding="utf-8") as f:
        
        f.write(html)

    print(f"HTML Report saved: {html_path}")
    return html_path


if __name__ == "__main__":
    # Latest JSON report dhundho
    import glob
    json_files = sorted(glob.glob("reports/*.json"))
    if not json_files:
        print("Pehle scanner.py chalao!")
    else:
        latest = json_files[-1]
        print(f"Using report: {latest}")
        html_path = generate_html_report(latest)
        print(f"Open in the Browser: {html_path}")