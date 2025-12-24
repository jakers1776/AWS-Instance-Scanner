# AWS Instance Scanner

A comprehensive Python tool to scan AWS EC2 instances and visualize how CloudWatch, CloudTrail, and Cost Explorer work together to provide monitoring, auditing, and cost management capabilities.

## Overview

This scanner provides a unified view of your EC2 instance by collecting and correlating data from multiple AWS services:

- **EC2**: Instance configuration and state
- **CloudWatch**: Performance metrics and monitoring data
- **CloudTrail**: Audit logs and API activity
- **Cost Explorer**: Usage costs and spending patterns

## Features

- 📊 **CloudWatch Metrics**: CPU utilization, network traffic, and disk I/O
- 📝 **CloudTrail Events**: Recent API calls and configuration changes
- 💰 **Cost Analysis**: Spending breakdown and cost trends
- 🔍 **Instance Details**: Complete configuration and network information
- 📈 **Integration Summary**: Explains how all AWS services work together

## Prerequisites

- Python 3.7+
- AWS account with an active EC2 instance
- AWS credentials configured

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/aws-instance-scanner.git
cd aws-instance-scanner
```

2. Install required dependencies:
```bash
pip install boto3
```

3. Configure AWS credentials:
```bash
aws configure
```

Or set environment variables:
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

## Required IAM Permissions

Your AWS user/role needs the following permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "cloudwatch:GetMetricStatistics",
        "cloudtrail:LookupEvents",
        "ce:GetCostAndUsage"
      ],
      "Resource": "*"
    }
  ]
}
```

## Usage

### Basic Usage

```python
from aws_scanner import AWSInstanceScanner

# Initialize scanner
scanner = AWSInstanceScanner(
    instance_id="i-1234567890abcdef0",
    region="us-east-1"
)

# Run complete scan
results = scanner.scan_all()
```

### Command Line Usage

```bash
python aws_scanner.py
```

Don't forget to update the `INSTANCE_ID` and `REGION` variables in the script:

```python
INSTANCE_ID = "i-1234567890abcdef0"  # Your instance ID
REGION = "us-east-1"  # Your AWS region
```

### Customizing Time Ranges

```python
# Get CloudWatch metrics for last 48 hours
cloudwatch_metrics = scanner.get_cloudwatch_metrics(hours=48)

# Get CloudTrail events for last 7 days
cloudtrail_events = scanner.get_cloudtrail_events(hours=168)

# Get cost data for last 90 days
cost_data = scanner.get_cost_data(days=90)
```

### Saving Results to JSON

```python
import json

results = scanner.scan_all()

with open('aws_scan_results.json', 'w') as f:
    json.dump(results, f, indent=2, default=str)
```

## Output Example

```
============================================================
EC2 INSTANCE DETAILS: i-1234567890abcdef0
============================================================
InstanceId          : i-1234567890abcdef0
InstanceType        : t2.micro
State               : running
LaunchTime          : 2024-12-01 10:30:00
AvailabilityZone    : us-east-1a
PrivateIpAddress    : 10.0.1.25
PublicIpAddress     : 54.123.45.67
VpcId               : vpc-abc12345
SubnetId            : subnet-xyz67890
SecurityGroups      : ['default', 'web-server']

============================================================
CLOUDWATCH METRICS (Last 24 hours)
============================================================
CPUUtilization      : 45.23 Percent
NetworkIn           : 1.25 GB
NetworkOut          : 850.50 MB
DiskReadBytes       : 125.75 MB
DiskWriteBytes      : 89.23 MB

============================================================
CLOUDTRAIL EVENTS (Last 24 hours, showing 20 most recent)
============================================================

[2024-12-24 08:30:15]
  Event: StartInstances
  User: john.doe@example.com
  EventId: abc-123-def-456

[2024-12-23 18:45:22]
  Event: ModifyInstanceAttribute
  User: admin@example.com
  EventId: xyz-789-uvw-012
```

## How It Works

### Integration Flow

1. **EC2 Instance → CloudWatch**
   - Instance generates metrics (CPU, Network, Disk I/O)
   - CloudWatch collects and stores these metrics
   - Can set alarms based on thresholds
   - Provides visibility into instance performance

2. **EC2 Instance → CloudTrail**
   - All API calls to EC2 are logged
   - Tracks who started/stopped/modified the instance
   - Provides audit trail for security and compliance
   - Helps troubleshoot configuration changes

3. **EC2 Instance → Cost Explorer**
   - Tracks usage hours and compute costs
   - Attributes costs by instance type
   - Helps optimize spending
   - Provides cost forecasting

## Troubleshooting

### "No CloudTrail events found"
- CloudTrail may not be enabled in your region
- Check that CloudTrail is logging management events
- Verify the instance has had recent API activity

### "Error fetching cost data"
- Cost Explorer requires specific IAM permissions
- Cost data may take 24 hours to appear
- Ensure Cost Explorer is enabled in your AWS account

### "InvalidInstanceID.NotFound"
- Verify the instance ID is correct
- Ensure you're using the correct AWS region
- Check that the instance hasn't been terminated

## Advanced Features

### Scanning Multiple Instances

```python
instance_ids = ["i-111", "i-222", "i-333"]

for instance_id in instance_ids:
    scanner = AWSInstanceScanner(instance_id, "us-east-1")
    results = scanner.scan_all()
    print(f"\n{'='*60}\n")
```

### Adding Custom Metrics

You can extend the `get_cloudwatch_metrics()` method to include additional metrics:

```python
metrics = {
    'CPUUtilization': {'Unit': 'Percent', 'Stat': 'Average'},
    'StatusCheckFailed': {'Unit': 'Count', 'Stat': 'Sum'},
    'NetworkPacketsIn': {'Unit': 'Count', 'Stat': 'Sum'},
    # Add your custom metrics here
}
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) - AWS SDK for Python
- Uses AWS CloudWatch, CloudTrail, and Cost Explorer APIs

## Support

If you encounter any issues or have questions:
- Open an issue on GitHub
- Check the [AWS documentation](https://docs.aws.amazon.com/)
- Review IAM permissions and CloudTrail configuration

## Roadmap

- [ ] Add visualization with matplotlib
- [ ] Support for multiple instances in a single scan
- [ ] Email/Slack notifications for anomalies
- [ ] Export to CSV/Excel
- [ ] Web dashboard interface
- [ ] Docker containerization
- [ ] Scheduled scanning with cron jobs

---

Made with ❤️ for AWS infrastructure monitoring