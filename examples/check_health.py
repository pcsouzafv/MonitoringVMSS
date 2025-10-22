"""
Simple VMSS Health Check Example
Quick script to check VMSS health status
"""

import requests
import argparse
import json
from datetime import datetime


def check_vmss_health(
    api_url: str,
    resource_group: str,
    vmss_name: str,
    portal_urls: str = None,
    cpu_threshold: float = 80.0,
    memory_threshold: float = 85.0
):
    """
    Check VMSS health status

    Args:
        api_url: Base URL of the monitoring API
        resource_group: Azure resource group name
        vmss_name: VMSS name
        portal_urls: Comma-separated list of portal URLs
        cpu_threshold: CPU threshold percentage
        memory_threshold: Memory threshold percentage
    """

    # Build endpoint URL
    endpoint = f"{api_url}/api/monitoring/vmss/{resource_group}/{vmss_name}"

    # Add query parameters
    params = {
        "cpu_threshold": cpu_threshold,
        "memory_threshold": memory_threshold
    }
    if portal_urls:
        params["portal_urls"] = portal_urls

    print(f"Checking health of VMSS: {vmss_name}")
    print(f"Resource Group: {resource_group}")
    print(f"Thresholds - CPU: {cpu_threshold}%, Memory: {memory_threshold}%")
    print("-" * 60)

    try:
        response = requests.get(endpoint, params=params, timeout=30)

        if response.status_code == 200:
            data = response.json()

            # Display overall status
            print(f"\n📊 OVERALL STATUS")
            print(f"Health: {data['overall_health'].upper()}")
            print(f"Timestamp: {data['timestamp']}")
            print(f"Subscription: {data['subscription_id']}")

            # Display instance summary
            print(f"\n🖥️  INSTANCES")
            print(f"Total: {data['instance_count']}")
            print(f"Healthy: {data['healthy_instances']}")
            print(f"Unhealthy: {data['unhealthy_instances']}")

            # Display capacity
            if data.get('capacity'):
                cap = data['capacity']
                print(f"\n📈 CAPACITY")
                print(f"Min: {cap['min']}, Current: {cap['current']}, Max: {cap['max']}")

            # Display metrics
            print(f"\n📊 METRICS")
            if data['avg_cpu_percent']:
                print(f"Average CPU: {data['avg_cpu_percent']:.2f}%")
            if data['avg_memory_percent']:
                print(f"Average Memory: {data['avg_memory_percent']:.2f}%")

            # Display instance details
            if data['instances']:
                print(f"\n🔍 INSTANCE DETAILS")
                for inst in data['instances']:
                    status_emoji = {
                        "healthy": "✅",
                        "degraded": "⚠️",
                        "unhealthy": "❌",
                        "unknown": "❓"
                    }
                    emoji = status_emoji.get(inst['health_status'], "?")

                    print(f"\n  Instance: {inst['instance_name']}")
                    print(f"    Status: {emoji} {inst['health_status']}")
                    print(f"    Power: {inst['power_state']}")
                    print(f"    Provisioning: {inst['provisioning_state']}")
                    if inst['cpu_percent']:
                        print(f"    CPU: {inst['cpu_percent']}%")
                    if inst['memory_percent']:
                        print(f"    Memory: {inst['memory_percent']}%")

            # Display portal checks
            if data['portal_checks']:
                print(f"\n🌐 PORTAL CHECKS")
                for portal in data['portal_checks']:
                    status = "✅ UP" if portal['is_available'] else "❌ DOWN"
                    print(f"\n  {portal['url']}")
                    print(f"    Status: {status}")
                    if portal['status_code']:
                        print(f"    HTTP Code: {portal['status_code']}")
                    if portal['response_time_ms']:
                        print(f"    Response Time: {portal['response_time_ms']}ms")
                    if portal['error_message']:
                        print(f"    Error: {portal['error_message']}")

            print("\n" + "-" * 60)
            print("✅ Health check completed successfully\n")

            return data

        else:
            print(f"\n❌ Error: HTTP {response.status_code}")
            print(f"Details: {response.text}\n")
            return None

    except requests.RequestException as e:
        print(f"\n❌ Connection error: {e}\n")
        return None
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        return None


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Check VMSS health status"
    )
    parser.add_argument(
        "--api-url",
        default="http://localhost:8000",
        help="API base URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--resource-group",
        required=True,
        help="Azure resource group name"
    )
    parser.add_argument(
        "--vmss-name",
        required=True,
        help="VMSS name"
    )
    parser.add_argument(
        "--portals",
        help="Comma-separated list of portal URLs to check"
    )
    parser.add_argument(
        "--cpu-threshold",
        type=float,
        default=80.0,
        help="CPU threshold percentage (default: 80)"
    )
    parser.add_argument(
        "--memory-threshold",
        type=float,
        default=85.0,
        help="Memory threshold percentage (default: 85)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format"
    )

    args = parser.parse_args()

    result = check_vmss_health(
        api_url=args.api_url,
        resource_group=args.resource_group,
        vmss_name=args.vmss_name,
        portal_urls=args.portals,
        cpu_threshold=args.cpu_threshold,
        memory_threshold=args.memory_threshold
    )

    if args.json and result:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
