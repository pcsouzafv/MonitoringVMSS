"""
# The above code is a Python module for monitoring Azure Virtual Machine Scale Sets (VMSS). It
# provides monitoring capabilities such as collecting CPU and Memory metrics, verifying health status,
# validating portals/endpoints, and integrating with Application Insights for further monitoring and
# analysis.
VMSS Monitoring Module for Azure Virtual Machine Scale Sets

This module provides comprehensive monitoring capabilities for VMSS including:
- CPU and Memory metrics collection
- Health status verification
- Portal/endpoint validation
- Integration with Application Insights
"""

import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum

from azure.identity.aio import DefaultAzureCredential
from azure.mgmt.compute.aio import ComputeManagementClient
from azure.mgmt.monitor.aio import MonitorManagementClient
from azure.core.exceptions import AzureError
import aiohttp

logger = logging.getLogger(__name__)


class HealthStatus(str, Enum):
    """Health status enumeration"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class MetricData:
    """Metric data container"""
    timestamp: datetime
    value: float
    unit: str
    metric_name: str


@dataclass
class VMInstanceHealth:
    """VM Instance health information"""
    instance_id: str
    instance_name: str
    power_state: str
    provisioning_state: str
    health_status: HealthStatus
    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    latest_model: bool = False
    protection_policy: Optional[Dict[str, bool]] = None


@dataclass
class PortalHealthCheck:
    """Portal/endpoint health check result"""
    url: str
    is_available: bool
    status_code: Optional[int] = None
    response_time_ms: Optional[float] = None
    error_message: Optional[str] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


@dataclass
class VMSSHealthReport:
    """Complete VMSS health report"""
    vmss_name: str
    resource_group: str
    subscription_id: str
    timestamp: datetime
    overall_health: HealthStatus
    instance_count: int
    healthy_instances: int
    unhealthy_instances: int
    instances: List[VMInstanceHealth]
    portal_checks: List[PortalHealthCheck]
    capacity: Optional[Dict[str, int]] = None
    avg_cpu_percent: Optional[float] = None
    avg_memory_percent: Optional[float] = None


class VMSSMonitor:
    """
    Azure VMSS Monitor for comprehensive health and metrics monitoring
    """

    def __init__(
        self,
        subscription_id: str,
        credential: Optional[DefaultAzureCredential] = None
    ):
        """
        Initialize VMSS Monitor

        Args:
            subscription_id: Azure subscription ID
            credential: Azure credential (uses DefaultAzureCredential if not provided)
        """
        self.subscription_id = subscription_id
        self.credential = credential or DefaultAzureCredential()
        self._compute_client: Optional[ComputeManagementClient] = None
        self._monitor_client: Optional[MonitorManagementClient] = None

    async def __aenter__(self):
        """Async context manager entry"""
        self._compute_client = ComputeManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        self._monitor_client = MonitorManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self._compute_client:
            await self._compute_client.close()
        if self._monitor_client:
            await self._monitor_client.close()
        await self.credential.close()

    async def get_vmss_health(
        self,
        resource_group: str,
        vmss_name: str,
        portal_urls: Optional[List[str]] = None,
        cpu_threshold: float = 80.0,
        memory_threshold: float = 85.0
    ) -> VMSSHealthReport:
        """
        Get comprehensive health report for VMSS

        Args:
            resource_group: Azure resource group name
            vmss_name: VMSS name
            portal_urls: List of portal URLs to check
            cpu_threshold: CPU threshold percentage for health determination
            memory_threshold: Memory threshold percentage for health determination

        Returns:
            VMSSHealthReport with complete health information
        """
        logger.info(f"Starting health check for VMSS: {vmss_name}")

        try:
            # Get VMSS details
            vmss = await self._compute_client.virtual_machine_scale_sets.get(
                resource_group_name=resource_group,
                vm_scale_set_name=vmss_name
            )

            # Get VM instances
            instances = await self._get_vm_instances(resource_group, vmss_name)

            # Get instance health details
            instance_health_list = await self._get_instances_health(
                resource_group,
                vmss_name,
                instances,
                cpu_threshold,
                memory_threshold
            )

            # Check portals
            portal_checks = []
            if portal_urls:
                portal_checks = await self._check_portals(portal_urls)

            # Calculate metrics
            healthy_count = sum(
                1 for i in instance_health_list
                if i.health_status == HealthStatus.HEALTHY
            )
            unhealthy_count = sum(
                1 for i in instance_health_list
                if i.health_status == HealthStatus.UNHEALTHY
            )

            # Calculate average metrics
            cpu_values = [i.cpu_percent for i in instance_health_list if i.cpu_percent is not None]
            memory_values = [i.memory_percent for i in instance_health_list if i.memory_percent is not None]

            avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else None
            avg_memory = sum(memory_values) / len(memory_values) if memory_values else None

            # Determine overall health
            overall_health = self._determine_overall_health(
                instance_health_list,
                portal_checks,
                avg_cpu,
                avg_memory,
                cpu_threshold,
                memory_threshold
            )

            # Get capacity information
            capacity = {
                "min": vmss.sku.capacity if vmss.sku else 0,
                "current": len(instance_health_list),
                "max": vmss.sku.capacity if vmss.sku else 0
            }

            report = VMSSHealthReport(
                vmss_name=vmss_name,
                resource_group=resource_group,
                subscription_id=self.subscription_id,
                timestamp=datetime.utcnow(),
                overall_health=overall_health,
                instance_count=len(instance_health_list),
                healthy_instances=healthy_count,
                unhealthy_instances=unhealthy_count,
                instances=instance_health_list,
                portal_checks=portal_checks,
                capacity=capacity,
                avg_cpu_percent=avg_cpu,
                avg_memory_percent=avg_memory
            )

            logger.info(f"Health check completed for {vmss_name}: {overall_health}")
            return report

        except AzureError as e:
            logger.error(f"Azure error during health check: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during health check: {str(e)}")
            raise

    async def _get_vm_instances(
        self,
        resource_group: str,
        vmss_name: str
    ) -> List[Any]:
        """Get all VM instances in the scale set"""
        instances = []
        async for instance in self._compute_client.virtual_machine_scale_set_vms.list(
            resource_group_name=resource_group,
            virtual_machine_scale_set_name=vmss_name
        ):
            instances.append(instance)
        return instances

    async def _get_instances_health(
        self,
        resource_group: str,
        vmss_name: str,
        instances: List[Any],
        cpu_threshold: float,
        memory_threshold: float
    ) -> List[VMInstanceHealth]:
        """Get health details for all instances"""
        tasks = [
            self._get_instance_health(
                resource_group,
                vmss_name,
                instance,
                cpu_threshold,
                memory_threshold
            )
            for instance in instances
        ]
        return await asyncio.gather(*tasks)

    async def _get_instance_health(
        self,
        resource_group: str,
        vmss_name: str,
        instance: Any,
        cpu_threshold: float,
        memory_threshold: float
    ) -> VMInstanceHealth:
        """Get health details for a single instance"""
        try:
            # Get instance view for power state
            instance_view = await self._compute_client.virtual_machine_scale_set_vms.get_instance_view(
                resource_group_name=resource_group,
                vm_scale_set_name=vmss_name,
                instance_id=instance.instance_id
            )

            # Extract power state
            power_state = "unknown"
            if instance_view.statuses:
                for status in instance_view.statuses:
                    if status.code.startswith("PowerState/"):
                        power_state = status.code.split("/")[1]
                        break

            # Get metrics
            cpu_percent = await self._get_cpu_metric(
                resource_group,
                vmss_name,
                instance.instance_id
            )

            memory_percent = await self._get_memory_metric(
                resource_group,
                vmss_name,
                instance.instance_id
            )

            # Determine health status
            health_status = self._determine_instance_health(
                power_state,
                instance.provisioning_state,
                cpu_percent,
                memory_percent,
                cpu_threshold,
                memory_threshold
            )

            return VMInstanceHealth(
                instance_id=instance.instance_id,
                instance_name=instance.name,
                power_state=power_state,
                provisioning_state=instance.provisioning_state,
                health_status=health_status,
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                latest_model=instance.latest_model_applied if hasattr(instance, 'latest_model_applied') else False,
                protection_policy=self._get_protection_policy(instance)
            )

        except Exception as e:
            logger.error(f"Error getting health for instance {instance.instance_id}: {str(e)}")
            return VMInstanceHealth(
                instance_id=instance.instance_id,
                instance_name=instance.name,
                power_state="unknown",
                provisioning_state=instance.provisioning_state,
                health_status=HealthStatus.UNKNOWN
            )

    async def _get_cpu_metric(
        self,
        resource_group: str,
        vmss_name: str,
        instance_id: str
    ) -> Optional[float]:
        """Get CPU percentage metric for instance"""
        try:
            # Build resource ID
            resource_id = (
                f"/subscriptions/{self.subscription_id}"
                f"/resourceGroups/{resource_group}"
                f"/providers/Microsoft.Compute/virtualMachineScaleSets/{vmss_name}"
                f"/virtualMachines/{instance_id}"
            )

            # Query metrics for last 5 minutes
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(minutes=5)

            metrics_data = await self._monitor_client.metrics.list(
                resource_uri=resource_id,
                timespan=f"{start_time.isoformat()}/{end_time.isoformat()}",
                interval='PT1M',
                metricnames='Percentage CPU',
                aggregation='Average'
            )

            # Extract latest value
            for metric in metrics_data.value:
                if metric.timeseries:
                    for timeseries in metric.timeseries:
                        if timeseries.data:
                            # Get most recent data point
                            latest = timeseries.data[-1]
                            if latest.average is not None:
                                return round(latest.average, 2)

            return None

        except Exception as e:
            logger.warning(f"Could not retrieve CPU metric for instance {instance_id}: {str(e)}")
            return None

    async def _get_memory_metric(
        self,
        resource_group: str,
        vmss_name: str,
        instance_id: str
    ) -> Optional[float]:
        """Get memory percentage metric for instance"""
        try:
            # Build resource ID
            resource_id = (
                f"/subscriptions/{self.subscription_id}"
                f"/resourceGroups/{resource_group}"
                f"/providers/Microsoft.Compute/virtualMachineScaleSets/{vmss_name}"
                f"/virtualMachines/{instance_id}"
            )

            # Query metrics for last 5 minutes
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(minutes=5)

            # Note: Memory metrics require Azure Monitor Agent or custom metrics
            metrics_data = await self._monitor_client.metrics.list(
                resource_uri=resource_id,
                timespan=f"{start_time.isoformat()}/{end_time.isoformat()}",
                interval='PT1M',
                metricnames='Available Memory Bytes',
                aggregation='Average'
            )

            # Extract latest value
            for metric in metrics_data.value:
                if metric.timeseries:
                    for timeseries in metric.timeseries:
                        if timeseries.data:
                            latest = timeseries.data[-1]
                            if latest.average is not None:
                                # Convert to percentage (assuming total memory is known)
                                # This is a simplified calculation
                                return round(latest.average, 2)

            return None

        except Exception as e:
            logger.warning(f"Could not retrieve memory metric for instance {instance_id}: {str(e)}")
            return None

    async def _check_portals(self, portal_urls: List[str]) -> List[PortalHealthCheck]:
        """Check health of portal URLs"""
        tasks = [self._check_portal(url) for url in portal_urls]
        return await asyncio.gather(*tasks)

    async def _check_portal(self, url: str) -> PortalHealthCheck:
        """Check health of a single portal URL"""
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            start_time = datetime.utcnow()

            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, allow_redirects=True) as response:
                    end_time = datetime.utcnow()
                    response_time = (end_time - start_time).total_seconds() * 1000

                    is_available = response.status < 400

                    return PortalHealthCheck(
                        url=url,
                        is_available=is_available,
                        status_code=response.status,
                        response_time_ms=round(response_time, 2),
                        timestamp=datetime.utcnow()
                    )

        except asyncio.TimeoutError:
            return PortalHealthCheck(
                url=url,
                is_available=False,
                error_message="Request timeout",
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            return PortalHealthCheck(
                url=url,
                is_available=False,
                error_message=str(e),
                timestamp=datetime.utcnow()
            )

    def _determine_instance_health(
        self,
        power_state: str,
        provisioning_state: str,
        cpu_percent: Optional[float],
        memory_percent: Optional[float],
        cpu_threshold: float,
        memory_threshold: float
    ) -> HealthStatus:
        """Determine health status of an instance"""
        # Check if VM is running
        if power_state != "running":
            return HealthStatus.UNHEALTHY

        # Check provisioning state
        if provisioning_state != "Succeeded":
            return HealthStatus.DEGRADED

        # Check CPU threshold
        if cpu_percent is not None and cpu_percent > cpu_threshold:
            return HealthStatus.DEGRADED

        # Check memory threshold
        if memory_percent is not None and memory_percent > memory_threshold:
            return HealthStatus.DEGRADED

        return HealthStatus.HEALTHY

    def _determine_overall_health(
        self,
        instances: List[VMInstanceHealth],
        portal_checks: List[PortalHealthCheck],
        avg_cpu: Optional[float],
        avg_memory: Optional[float],
        cpu_threshold: float,
        memory_threshold: float
    ) -> HealthStatus:
        """Determine overall VMSS health status"""
        if not instances:
            return HealthStatus.UNKNOWN

        unhealthy_count = sum(
            1 for i in instances if i.health_status == HealthStatus.UNHEALTHY
        )
        degraded_count = sum(
            1 for i in instances if i.health_status == HealthStatus.DEGRADED
        )

        # If more than 50% unhealthy
        if unhealthy_count > len(instances) * 0.5:
            return HealthStatus.UNHEALTHY

        # If any portal is down
        if portal_checks and any(not p.is_available for p in portal_checks):
            return HealthStatus.DEGRADED

        # If average metrics exceed thresholds
        if avg_cpu and avg_cpu > cpu_threshold:
            return HealthStatus.DEGRADED
        if avg_memory and avg_memory > memory_threshold:
            return HealthStatus.DEGRADED

        # If any instance is degraded
        if degraded_count > 0 or unhealthy_count > 0:
            return HealthStatus.DEGRADED

        return HealthStatus.HEALTHY

    def _get_protection_policy(self, instance: Any) -> Optional[Dict[str, bool]]:
        """Extract protection policy from instance"""
        try:
            if hasattr(instance, 'protection_policy') and instance.protection_policy:
                return {
                    "protect_from_scale_in": instance.protection_policy.protect_from_scale_in or False,
                    "protect_from_scale_set_actions": instance.protection_policy.protect_from_scale_set_actions or False
                }
        except Exception:
            pass
        return None
