"""
Continuous VMSS Monitoring Example
Monitors a VMSS continuously and logs health status
"""

import asyncio
import aiohttp
from datetime import datetime
import argparse
import sys


async def monitor_vmss_continuously(
    api_url: str,
    resource_group: str,
    vmss_name: str,
    interval_seconds: int = 60,
    portal_urls: str = None
):
    """
    Monitor VMSS continuously

    Args:
        api_url: Base URL of the monitoring API
        resource_group: Azure resource group name
        vmss_name: VMSS name
        interval_seconds: Check interval in seconds
        portal_urls: Comma-separated list of portal URLs to check
    """

    # Build API endpoint
    endpoint = f"{api_url}/api/monitoring/vmss/{resource_group}/{vmss_name}"
    if portal_urls:
        endpoint += f"?portal_urls={portal_urls}"

    print(f"Starting continuous monitoring of {vmss_name}")
    print(f"Checking every {interval_seconds} seconds")
    print(f"Press Ctrl+C to stop\n")

    async with aiohttp.ClientSession() as session:
        iteration = 0
        while True:
            iteration += 1
            try:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Check #{iteration}")

                async with session.get(endpoint) as response:
                    if response.status == 200:
                        data = await response.json()

                        # Display health status
                        health_emoji = {
                            "healthy": "✅",
                            "degraded": "⚠️",
                            "unhealthy": "❌",
                            "unknown": "❓"
                        }

                        health = data['overall_health']
                        emoji = health_emoji.get(health, "?")

                        print(f"  Overall Health: {emoji} {health.upper()}")
                        print(f"  Instances: {data['healthy_instances']}/{data['instance_count']} healthy")

                        if data['avg_cpu_percent']:
                            cpu_emoji = "🔴" if data['avg_cpu_percent'] > 80 else "🟢"
                            print(f"  Avg CPU: {cpu_emoji} {data['avg_cpu_percent']:.1f}%")

                        if data['avg_memory_percent']:
                            mem_emoji = "🔴" if data['avg_memory_percent'] > 85 else "🟢"
                            print(f"  Avg Memory: {mem_emoji} {data['avg_memory_percent']:.1f}%")

                        # Check portal status
                        if data['portal_checks']:
                            unavailable = sum(1 for p in data['portal_checks'] if not p['is_available'])
                            if unavailable > 0:
                                print(f"  Portals: ⚠️ {unavailable} unavailable")
                            else:
                                print(f"  Portals: ✅ All available")

                        # Alert on unhealthy status
                        if health == "unhealthy":
                            print(f"  🚨 ALERT: VMSS is UNHEALTHY!")
                        elif health == "degraded":
                            print(f"  ⚠️ WARNING: VMSS is DEGRADED")

                    else:
                        print(f"  ❌ Error: HTTP {response.status}")
                        error_text = await response.text()
                        print(f"  Details: {error_text[:100]}")

            except aiohttp.ClientError as e:
                print(f"  ❌ Connection error: {e}")
            except Exception as e:
                print(f"  ❌ Unexpected error: {e}")

            print()  # Empty line for readability

            # Wait for next iteration
            await asyncio.sleep(interval_seconds)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Continuous VMSS monitoring"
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
        "--interval",
        type=int,
        default=60,
        help="Check interval in seconds (default: 60)"
    )
    parser.add_argument(
        "--portals",
        help="Comma-separated list of portal URLs to check"
    )

    args = parser.parse_args()

    try:
        asyncio.run(monitor_vmss_continuously(
            api_url=args.api_url,
            resource_group=args.resource_group,
            vmss_name=args.vmss_name,
            interval_seconds=args.interval,
            portal_urls=args.portals
        ))
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
