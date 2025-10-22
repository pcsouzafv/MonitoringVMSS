"""
Unit tests for VMSS Monitor module
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch
from monitoring.vmss_monitor import (
    VMSSMonitor,
    VMSSHealthReport,
    VMInstanceHealth,
    PortalHealthCheck,
    HealthStatus
)


@pytest.fixture
def mock_subscription_id():
    """Fixture for subscription ID"""
    return "12345678-1234-1234-1234-123456789012"


@pytest.fixture
def mock_credential():
    """Fixture for Azure credential"""
    with patch('monitoring.vmss_monitor.DefaultAzureCredential') as mock:
        yield mock.return_value


@pytest.fixture
def vmss_monitor(mock_subscription_id, mock_credential):
    """Fixture for VMSSMonitor instance"""
    return VMSSMonitor(
        subscription_id=mock_subscription_id,
        credential=mock_credential
    )


class TestHealthStatus:
    """Tests for HealthStatus enum"""

    def test_health_status_values(self):
        """Test HealthStatus enum values"""
        assert HealthStatus.HEALTHY == "healthy"
        assert HealthStatus.DEGRADED == "degraded"
        assert HealthStatus.UNHEALTHY == "unhealthy"
        assert HealthStatus.UNKNOWN == "unknown"


class TestVMInstanceHealth:
    """Tests for VMInstanceHealth dataclass"""

    def test_vm_instance_health_creation(self):
        """Test creating VMInstanceHealth instance"""
        instance = VMInstanceHealth(
            instance_id="1",
            instance_name="vm-instance-1",
            power_state="running",
            provisioning_state="Succeeded",
            health_status=HealthStatus.HEALTHY,
            cpu_percent=45.5,
            memory_percent=60.2
        )

        assert instance.instance_id == "1"
        assert instance.instance_name == "vm-instance-1"
        assert instance.power_state == "running"
        assert instance.provisioning_state == "Succeeded"
        assert instance.health_status == HealthStatus.HEALTHY
        assert instance.cpu_percent == 45.5
        assert instance.memory_percent == 60.2


class TestPortalHealthCheck:
    """Tests for PortalHealthCheck dataclass"""

    def test_portal_health_check_creation(self):
        """Test creating PortalHealthCheck instance"""
        portal = PortalHealthCheck(
            url="https://example.com",
            is_available=True,
            status_code=200,
            response_time_ms=150.5
        )

        assert portal.url == "https://example.com"
        assert portal.is_available is True
        assert portal.status_code == 200
        assert portal.response_time_ms == 150.5
        assert isinstance(portal.timestamp, datetime)

    def test_portal_health_check_with_error(self):
        """Test PortalHealthCheck with error"""
        portal = PortalHealthCheck(
            url="https://example.com",
            is_available=False,
            error_message="Connection timeout"
        )

        assert portal.is_available is False
        assert portal.error_message == "Connection timeout"
        assert portal.status_code is None


class TestVMSSMonitor:
    """Tests for VMSSMonitor class"""

    def test_vmss_monitor_initialization(self, vmss_monitor, mock_subscription_id):
        """Test VMSSMonitor initialization"""
        assert vmss_monitor.subscription_id == mock_subscription_id
        assert vmss_monitor.credential is not None

    @pytest.mark.asyncio
    async def test_context_manager(self, mock_subscription_id):
        """Test async context manager"""
        with patch('monitoring.vmss_monitor.ComputeManagementClient') as mock_compute, \
             patch('monitoring.vmss_monitor.MonitorManagementClient') as mock_monitor, \
             patch('monitoring.vmss_monitor.DefaultAzureCredential') as mock_cred:

            async with VMSSMonitor(subscription_id=mock_subscription_id) as monitor:
                assert monitor is not None
                assert monitor._compute_client is not None
                assert monitor._monitor_client is not None

    def test_determine_instance_health_healthy(self, vmss_monitor):
        """Test determining healthy instance status"""
        health = vmss_monitor._determine_instance_health(
            power_state="running",
            provisioning_state="Succeeded",
            cpu_percent=50.0,
            memory_percent=60.0,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.HEALTHY

    def test_determine_instance_health_unhealthy_stopped(self, vmss_monitor):
        """Test determining unhealthy instance (stopped VM)"""
        health = vmss_monitor._determine_instance_health(
            power_state="stopped",
            provisioning_state="Succeeded",
            cpu_percent=20.0,
            memory_percent=30.0,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.UNHEALTHY

    def test_determine_instance_health_degraded_cpu(self, vmss_monitor):
        """Test determining degraded instance (high CPU)"""
        health = vmss_monitor._determine_instance_health(
            power_state="running",
            provisioning_state="Succeeded",
            cpu_percent=85.0,
            memory_percent=60.0,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.DEGRADED

    def test_determine_instance_health_degraded_memory(self, vmss_monitor):
        """Test determining degraded instance (high memory)"""
        health = vmss_monitor._determine_instance_health(
            power_state="running",
            provisioning_state="Succeeded",
            cpu_percent=50.0,
            memory_percent=90.0,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.DEGRADED

    def test_determine_instance_health_degraded_provisioning(self, vmss_monitor):
        """Test determining degraded instance (provisioning failed)"""
        health = vmss_monitor._determine_instance_health(
            power_state="running",
            provisioning_state="Failed",
            cpu_percent=50.0,
            memory_percent=60.0,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.DEGRADED

    def test_determine_overall_health_healthy(self, vmss_monitor):
        """Test determining overall healthy status"""
        instances = [
            VMInstanceHealth(
                instance_id="1",
                instance_name="vm-1",
                power_state="running",
                provisioning_state="Succeeded",
                health_status=HealthStatus.HEALTHY,
                cpu_percent=50.0,
                memory_percent=60.0
            ),
            VMInstanceHealth(
                instance_id="2",
                instance_name="vm-2",
                power_state="running",
                provisioning_state="Succeeded",
                health_status=HealthStatus.HEALTHY,
                cpu_percent=55.0,
                memory_percent=65.0
            )
        ]

        portal_checks = [
            PortalHealthCheck(
                url="https://portal1.com",
                is_available=True,
                status_code=200
            )
        ]

        health = vmss_monitor._determine_overall_health(
            instances=instances,
            portal_checks=portal_checks,
            avg_cpu=52.5,
            avg_memory=62.5,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.HEALTHY

    def test_determine_overall_health_degraded_portal(self, vmss_monitor):
        """Test determining degraded status (portal down)"""
        instances = [
            VMInstanceHealth(
                instance_id="1",
                instance_name="vm-1",
                power_state="running",
                provisioning_state="Succeeded",
                health_status=HealthStatus.HEALTHY,
                cpu_percent=50.0,
                memory_percent=60.0
            )
        ]

        portal_checks = [
            PortalHealthCheck(
                url="https://portal1.com",
                is_available=False,
                error_message="Timeout"
            )
        ]

        health = vmss_monitor._determine_overall_health(
            instances=instances,
            portal_checks=portal_checks,
            avg_cpu=50.0,
            avg_memory=60.0,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.DEGRADED

    def test_determine_overall_health_unhealthy(self, vmss_monitor):
        """Test determining unhealthy status (most instances unhealthy)"""
        instances = [
            VMInstanceHealth(
                instance_id="1",
                instance_name="vm-1",
                power_state="stopped",
                provisioning_state="Succeeded",
                health_status=HealthStatus.UNHEALTHY
            ),
            VMInstanceHealth(
                instance_id="2",
                instance_name="vm-2",
                power_state="stopped",
                provisioning_state="Succeeded",
                health_status=HealthStatus.UNHEALTHY
            ),
            VMInstanceHealth(
                instance_id="3",
                instance_name="vm-3",
                power_state="running",
                provisioning_state="Succeeded",
                health_status=HealthStatus.HEALTHY
            )
        ]

        health = vmss_monitor._determine_overall_health(
            instances=instances,
            portal_checks=[],
            avg_cpu=None,
            avg_memory=None,
            cpu_threshold=80.0,
            memory_threshold=85.0
        )
        assert health == HealthStatus.UNHEALTHY

    def test_get_protection_policy(self, vmss_monitor):
        """Test extracting protection policy"""
        mock_instance = MagicMock()
        mock_instance.protection_policy.protect_from_scale_in = True
        mock_instance.protection_policy.protect_from_scale_set_actions = False

        policy = vmss_monitor._get_protection_policy(mock_instance)

        assert policy is not None
        assert policy["protect_from_scale_in"] is True
        assert policy["protect_from_scale_set_actions"] is False

    def test_get_protection_policy_none(self, vmss_monitor):
        """Test protection policy when not available"""
        mock_instance = MagicMock()
        mock_instance.protection_policy = None

        policy = vmss_monitor._get_protection_policy(mock_instance)

        assert policy is None

    @pytest.mark.asyncio
    async def test_check_portal_success(self, vmss_monitor):
        """Test checking portal health - success"""
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.__aenter__.return_value = mock_response
        mock_response.__aexit__.return_value = None

        mock_session = AsyncMock()
        mock_session.get.return_value = mock_response
        mock_session.__aenter__.return_value = mock_session
        mock_session.__aexit__.return_value = None

        with patch('aiohttp.ClientSession', return_value=mock_session):
            result = await vmss_monitor._check_portal("https://example.com")

        assert result.url == "https://example.com"
        assert result.is_available is True
        assert result.status_code == 200
        assert result.response_time_ms is not None

    @pytest.mark.asyncio
    async def test_check_portal_timeout(self, vmss_monitor):
        """Test checking portal health - timeout"""
        mock_session = AsyncMock()
        mock_session.get.side_effect = TimeoutError()
        mock_session.__aenter__.return_value = mock_session
        mock_session.__aexit__.return_value = None

        with patch('aiohttp.ClientSession', return_value=mock_session):
            result = await vmss_monitor._check_portal("https://example.com")

        assert result.url == "https://example.com"
        assert result.is_available is False
        assert result.error_message == "Request timeout"

    @pytest.mark.asyncio
    async def test_check_portals(self, vmss_monitor):
        """Test checking multiple portals"""
        urls = ["https://portal1.com", "https://portal2.com"]

        with patch.object(vmss_monitor, '_check_portal') as mock_check:
            mock_check.side_effect = [
                PortalHealthCheck(
                    url=urls[0],
                    is_available=True,
                    status_code=200
                ),
                PortalHealthCheck(
                    url=urls[1],
                    is_available=True,
                    status_code=200
                )
            ]

            results = await vmss_monitor._check_portals(urls)

        assert len(results) == 2
        assert results[0].url == urls[0]
        assert results[1].url == urls[1]


class TestVMSSHealthReport:
    """Tests for VMSSHealthReport dataclass"""

    def test_vmss_health_report_creation(self):
        """Test creating VMSSHealthReport"""
        instances = [
            VMInstanceHealth(
                instance_id="1",
                instance_name="vm-1",
                power_state="running",
                provisioning_state="Succeeded",
                health_status=HealthStatus.HEALTHY
            )
        ]

        portals = [
            PortalHealthCheck(
                url="https://portal.com",
                is_available=True,
                status_code=200
            )
        ]

        report = VMSSHealthReport(
            vmss_name="test-vmss",
            resource_group="test-rg",
            subscription_id="12345678-1234-1234-1234-123456789012",
            timestamp=datetime.utcnow(),
            overall_health=HealthStatus.HEALTHY,
            instance_count=1,
            healthy_instances=1,
            unhealthy_instances=0,
            instances=instances,
            portal_checks=portals,
            avg_cpu_percent=50.0,
            avg_memory_percent=60.0
        )

        assert report.vmss_name == "test-vmss"
        assert report.resource_group == "test-rg"
        assert report.overall_health == HealthStatus.HEALTHY
        assert report.instance_count == 1
        assert len(report.instances) == 1
        assert len(report.portal_checks) == 1
