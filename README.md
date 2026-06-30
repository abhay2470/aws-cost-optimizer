# AWS Cost Optimizer

A Python tool that scans an AWS account to find wasteful resources — stopped EC2 instances, unattached EBS volumes, idle Elastic IPs, and old snapshots — then generates a visual HTML cost report with estimated monthly savings.

## Tech Stack

![AWS](https://img.shields.io/badge/AWS-%23FF9900.svg?style=for-the-badge&logo=amazon-aws&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Boto3](https://img.shields.io/badge/boto3-AWS%20SDK-orange?style=for-the-badge)

## Screenshot

![Cost Report](screenshots/report.png)

## What It Finds

| Resource | Why It's Wasteful | Estimated Cost |
|----------|-------------------|-----------------|
| Stopped EC2 instances | Still incur EBS storage cost | $10-50/month |
| Unattached EBS volumes | No instance using them, but billed | $0.10/GB/month |
| Idle Elastic IPs | AWS charges for unassociated IPs | $3.6/month |
| Old EBS snapshots (30+ days) | Storage cost accumulates | $0.05/GB/month |
| Empty S3 buckets | Cleanup recommended | Management overhead |

## Features

- Scans 5 different AWS resource types in a single run
- Generates JSON report for programmatic use
- Generates a styled HTML report for visual review
- Estimated monthly savings calculation
- Unit tested with mocked AWS responses (no live AWS calls needed for tests)

## Project Structure

E:.
│   .env
│   .gitignore
│   README.md
│   requirements.txt
│
├───reports
│       cost-report-2026-06-29_11-16-00.json
│       cost-report-2026-06-29_11-19-55.html
│       cost-report-2026-06-29_11-22-28.html
│
├───screenshots
│       report.png
│
├───src
│   │   report-generator.py
│   │   scanner.py
│   │
│   └───__pycache__
│           scanner.cpython-311.pyc
│
└───tests
        test_scanner.py

## Setup

### Prerequisites

- Python 3.10+
- AWS account with an IAM user (read-only access is sufficient)

### IAM Permissions Required

AmazonEC2ReadOnlyAccess
AmazonS3FullAccess (for listing buckets)

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/aws-cost-optimizer
cd aws-cost-optimizer
pip install -r requirements.txt
```

### Configure AWS credentials

```bash
aws configure
```

Or create a `.env` file:


## Usage

### Run the scanner

```bash
python src/scanner.py
```

This scans your AWS account and saves a JSON report to `reports/`.

### Generate HTML report

```bash
python src/report_generator.py
```

Opens a styled report showing all wasteful resources with estimated savings.

### Run tests

```bash
python -m pytest tests/ -v
```

## Example Output
AWS Cost Optimizer starting...
Region: us-east-1
Scanning stopped EC2 instances...
Found 2 stopped EC2 instances
Scanning unattached EBS volumes...
Found 0 unattached EBS volumes
Scanning idle Elastic IPs...
Found 1 idle Elastic IPs
Scanning old EBS snapshots...
Found 0 old snapshots (30+ days)
Scanning S3 buckets...
Found 0 empty S3 buckets
AWS COST OPTIMIZATION REPORT
Total wasteful resources found: 3
EC2 Instance         → 2 found
Elastic IP           → 1 found
Estimated Monthly Waste: ~$34/month


## What I Learned

- AWS SDK (boto3) for programmatic resource scanning
- IAM least-privilege access setup
- EC2, EBS, S3, and Elastic IP APIs
- Cost estimation logic for cloud resources
- Unit testing with mocks (no live API calls in tests)
- Generating dynamic HTML reports with Python