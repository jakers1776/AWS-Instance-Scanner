import boto3
from datetime import datetime, timedelta
import json
from collections import defaultdict

class AWSInstanceScanner:
    def __init__(self, instance_id, region='us-east-1'):
        """Initialize AWS clients for scanning."""
        self.instance_id = instance_id
        self.region = region
        
        # Initialize AWS clients
        self.ec2 = boto3.client('ec2', region_name=region)
        self.cloudwatch = boto3.client('cloudwatch', region_name=region)
        self.cloudtrail = boto3.client('cloudtrail', region_name=region)
        self.ce = boto3.client('ce', region_name=region)
        
    def get_instance_details(self):
        """Get EC2 instance details."""
        print(f"\n{'='*60}")
        print(f"EC2 INSTANCE DETAILS: {self.instance_id}")
        print(f"{'='*60}")
        
        try:
            response = self.ec2.describe_instances(InstanceIds=[self.instance_id])
            instance = response['Reservations'][0]['Instances'][0]
            
            details = {
                'InstanceId': instance['InstanceId'],
                'InstanceType': instance['InstanceType'],
                'State': instance['State']['Name'],
                'LaunchTime': instance['LaunchTime'],
                'AvailabilityZone': instance['Placement']['AvailabilityZone'],
                'PrivateIpAddress': instance.get('PrivateIpAddress', 'N/A'),
                'PublicIpAddress': instance.get('PublicIpAddress', 'N/A'),
                'VpcId': instance.get('VpcId', 'N/A'),
                'SubnetId': instance.get('SubnetId', 'N/A'),
                'SecurityGroups': [sg['GroupName'] for sg in instance['SecurityGroups']]
            }
            
            for key, value in details.items():
                print(f"{key:20}: {value}")
            
            return details
        except Exception as e:
            print(f"Error fetching instance details: {e}")
            return None
    
    def get_cloudwatch_metrics(self, hours=24):
        """Get CloudWatch metrics for the instance."""
        print(f"\n{'='*60}")
        print(f"CLOUDWATCH METRICS (Last {hours} hours)")
        print(f"{'='*60}")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        metrics = {
            'CPUUtilization': {'Unit': 'Percent', 'Stat': 'Average'},
            'NetworkIn': {'Unit': 'Bytes', 'Stat': 'Sum'},
            'NetworkOut': {'Unit': 'Bytes', 'Stat': 'Sum'},
            'DiskReadBytes': {'Unit': 'Bytes', 'Stat': 'Sum'},
            'DiskWriteBytes': {'Unit': 'Bytes', 'Stat': 'Sum'}
        }
        
        results = {}
        
        for metric_name, config in metrics.items():
            try:
                response = self.cloudwatch.get_metric_statistics(
                    Namespace='AWS/EC2',
                    MetricName=metric_name,
                    Dimensions=[{'Name': 'InstanceId', 'Value': self.instance_id}],
                    StartTime=start_time,
                    EndTime=end_time,
                    Period=3600,  # 1 hour
                    Statistics=[config['Stat']]
                )
                
                datapoints = response['Datapoints']
                if datapoints:
                    latest = max(datapoints, key=lambda x: x['Timestamp'])
                    value = latest[config['Stat']]
                    
                    # Format large numbers
                    if config['Unit'] == 'Bytes' and value > 1024:
                        if value > 1024**3:
                            formatted = f"{value / 1024**3:.2f} GB"
                        elif value > 1024**2:
                            formatted = f"{value / 1024**2:.2f} MB"
                        else:
                            formatted = f"{value / 1024:.2f} KB"
                    else:
                        formatted = f"{value:.2f} {config['Unit']}"
                    
                    results[metric_name] = {
                        'Value': value,
                        'Formatted': formatted,
                        'Timestamp': latest['Timestamp']
                    }
                    
                    print(f"{metric_name:20}: {formatted}")
                else:
                    print(f"{metric_name:20}: No data available")
                    
            except Exception as e:
                print(f"{metric_name:20}: Error - {e}")
        
        return results
    
    def get_cloudtrail_events(self, hours=24, max_events=20):
        """Get CloudTrail events related to the instance."""
        print(f"\n{'='*60}")
        print(f"CLOUDTRAIL EVENTS (Last {hours} hours, showing {max_events} most recent)")
        print(f"{'='*60}")
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        try:
            response = self.cloudtrail.lookup_events(
                LookupAttributes=[
                    {
                        'AttributeKey': 'ResourceName',
                        'AttributeValue': self.instance_id
                    }
                ],
                StartTime=start_time,
                EndTime=end_time,
                MaxResults=max_events
            )
            
            events = response.get('Events', [])
            
            if not events:
                print("No CloudTrail events found for this instance.")
                return []
            
            event_summary = []
            for event in events:
                event_info = {
                    'EventName': event['EventName'],
                    'EventTime': event['EventTime'],
                    'Username': event.get('Username', 'N/A'),
                    'EventId': event['EventId']
                }
                event_summary.append(event_info)
                
                print(f"\n[{event['EventTime']}]")
                print(f"  Event: {event['EventName']}")
                print(f"  User: {event.get('Username', 'N/A')}")
                print(f"  EventId: {event['EventId']}")
            
            return event_summary
            
        except Exception as e:
            print(f"Error fetching CloudTrail events: {e}")
            return []
    
    def get_cost_data(self, days=30):
        """Get cost data from Cost Explorer."""
        print(f"\n{'='*60}")
        print(f"COST EXPLORER DATA (Last {days} days)")
        print(f"{'='*60}")
        
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days)
        
        try:
            response = self.ce.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.isoformat(),
                    'End': end_date.isoformat()
                },
                Granularity='MONTHLY',
                Metrics=['UnblendedCost'],
                Filter={
                    'Dimensions': {
                        'Key': 'INSTANCE_TYPE',
                        'Values': [self.ec2.describe_instances(
                            InstanceIds=[self.instance_id]
                        )['Reservations'][0]['Instances'][0]['InstanceType']]
                    }
                }
            )
            
            total_cost = 0
            for result in response['ResultsByTime']:
                amount = float(result['Total']['UnblendedCost']['Amount'])
                total_cost += amount
                period = result['TimePeriod']['Start']
                print(f"Period {period}: ${amount:.2f}")
            
            print(f"\nEstimated Total Cost: ${total_cost:.2f}")
            
            return {
                'TotalCost': total_cost,
                'Period': f"{days} days",
                'Details': response['ResultsByTime']
            }
            
        except Exception as e:
            print(f"Error fetching cost data: {e}")
            print("Note: Cost Explorer may require specific IAM permissions")
            return None
    
    def generate_summary(self):
        """Generate a comprehensive summary showing how everything works together."""
        print(f"\n{'='*60}")
        print("INTEGRATION SUMMARY: How Everything Works Together")
        print(f"{'='*60}")
        
        print("""
EC2 Instance → CloudWatch:
  • Instance generates metrics (CPU, Network, Disk I/O)
  • CloudWatch collects and stores these metrics
  • Can set alarms based on thresholds
  • Provides visibility into instance performance

EC2 Instance → CloudTrail:
  • All API calls to EC2 are logged
  • Tracks who started/stopped/modified the instance
  • Provides audit trail for security and compliance
  • Helps troubleshoot configuration changes

EC2 Instance → Cost Explorer:
  • Tracks usage hours and compute costs
  • Attributes costs by instance type
  • Helps optimize spending
  • Provides cost forecasting

Integration Flow:
  1. You launch/modify EC2 instance → CloudTrail logs the action
  2. Instance runs → CloudWatch monitors performance
  3. Resources consumed → Cost Explorer tracks spending
  4. All data helps you: monitor, troubleshoot, audit, and optimize
        """)
    
    def scan_all(self):
        """Run complete scan of the instance."""
        print(f"\nStarting comprehensive AWS scan for instance: {self.instance_id}")
        print(f"Region: {self.region}")
        print(f"Scan Time: {datetime.utcnow().isoformat()}")
        
        # Get all data
        instance_details = self.get_instance_details()
        cloudwatch_metrics = self.get_cloudwatch_metrics(hours=24)
        cloudtrail_events = self.get_cloudtrail_events(hours=24)
        cost_data = self.get_cost_data(days=30)
        
        # Generate summary
        self.generate_summary()
        
        return {
            'instance_details': instance_details,
            'cloudwatch_metrics': cloudwatch_metrics,
            'cloudtrail_events': cloudtrail_events,
            'cost_data': cost_data
        }


# Example usage
if __name__ == "__main__":
    # Replace with your instance ID and region
    INSTANCE_ID = "i-1234567890abcdef0"  # Replace with your instance ID
    REGION = "us-east-1"  # Replace with your region
    
    # Create scanner
    scanner = AWSInstanceScanner(INSTANCE_ID, REGION)
    
    # Run complete scan
    results = scanner.scan_all()
    
    # Optionally save to JSON
    # with open('aws_scan_results.json', 'w') as f:
    #     json.dump(results, f, indent=2, default=str)