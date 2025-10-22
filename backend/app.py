"""
Azure VMSS Monitoring API Server
FastAPI application for VMSS health monitoring
"""

import os
import logging
from typing import Optional
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Azure VMSS Monitoring API",
    description="API for monitoring Azure Virtual Machine Scale Sets health, metrics, and portals",
    version="1.0.0"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Azure VMSS Monitoring API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/healthz",
            "vmss_monitoring": "/api/monitoring/vmss/{resource_group}/{vmss_name}",
            "portal_checks": "/api/monitoring/portals"
        }
    }


@app.get("/healthz")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "vmss-monitoring-api"
    }


@app.get("/api/monitoring/vmss/{resource_group}/{vmss_name}")
async def get_vmss_health_status(
    resource_group: str,
    vmss_name: str,
    request: Request,
    portal_urls: Optional[str] = Query(None, description="Comma-separated list of portal URLs to check"),
    cpu_threshold: float = Query(
        float(os.getenv("DEFAULT_CPU_THRESHOLD", "80.0")),
        description="CPU threshold percentage"
    ),
    memory_threshold: float = Query(
        float(os.getenv("DEFAULT_MEMORY_THRESHOLD", "85.0")),
        description="Memory threshold percentage"
    )
):
    """
    Get comprehensive health report for a VMSS including CPU, memory, and portal checks.

    Args:
        resource_group: Azure resource group name
        vmss_name: VMSS name
        portal_urls: Comma-separated list of portal URLs to check
        cpu_threshold: CPU threshold percentage for health determination
        memory_threshold: Memory threshold percentage for health determination

    Returns:
        VMSS health report with instance details and portal checks
    """
    from monitoring.vmss_monitor import VMSSMonitor

    try:
        # Get subscription ID from environment
        subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        if not subscription_id:
            raise HTTPException(
                status_code=400,
                detail="Azure subscription ID not configured. Set AZURE_SUBSCRIPTION_ID environment variable."
            )

        # Parse portal URLs if provided
        portal_list = None
        if portal_urls:
            portal_list = [url.strip() for url in portal_urls.split(",")]

        # Create monitor and get health report
        async with VMSSMonitor(subscription_id=subscription_id) as monitor:
            health_report = await monitor.get_vmss_health(
                resource_group=resource_group,
                vmss_name=vmss_name,
                portal_urls=portal_list,
                cpu_threshold=cpu_threshold,
                memory_threshold=memory_threshold
            )

        # Convert to dict for JSON response
        return {
            "vmss_name": health_report.vmss_name,
            "resource_group": health_report.resource_group,
            "subscription_id": health_report.subscription_id,
            "timestamp": health_report.timestamp.isoformat(),
            "overall_health": health_report.overall_health,
            "instance_count": health_report.instance_count,
            "healthy_instances": health_report.healthy_instances,
            "unhealthy_instances": health_report.unhealthy_instances,
            "capacity": health_report.capacity,
            "avg_cpu_percent": health_report.avg_cpu_percent,
            "avg_memory_percent": health_report.avg_memory_percent,
            "instances": [
                {
                    "instance_id": inst.instance_id,
                    "instance_name": inst.instance_name,
                    "power_state": inst.power_state,
                    "provisioning_state": inst.provisioning_state,
                    "health_status": inst.health_status,
                    "cpu_percent": inst.cpu_percent,
                    "memory_percent": inst.memory_percent,
                    "latest_model": inst.latest_model,
                    "protection_policy": inst.protection_policy
                }
                for inst in health_report.instances
            ],
            "portal_checks": [
                {
                    "url": portal.url,
                    "is_available": portal.is_available,
                    "status_code": portal.status_code,
                    "response_time_ms": portal.response_time_ms,
                    "error_message": portal.error_message,
                    "timestamp": portal.timestamp.isoformat()
                }
                for portal in health_report.portal_checks
            ]
        }

    except Exception as e:
        logger.error(f"Error getting VMSS health: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving VMSS health: {str(e)}"
        )


@app.get("/api/monitoring/portals")
async def check_portals_health(
    request: Request,
    urls: str = Query(..., description="Comma-separated list of URLs to check")
):
    """
    Check health of multiple portal URLs.

    Args:
        urls: Comma-separated list of portal URLs to check

    Returns:
        Portal health check results
    """
    from monitoring.vmss_monitor import VMSSMonitor

    try:
        # Parse URLs
        portal_list = [url.strip() for url in urls.split(",")]
        if not portal_list:
            raise HTTPException(
                status_code=400,
                detail="No URLs provided"
            )

        # Get subscription ID (required for monitor initialization)
        subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        if not subscription_id:
            raise HTTPException(
                status_code=400,
                detail="Azure subscription ID not configured"
            )

        # Check portals
        async with VMSSMonitor(subscription_id=subscription_id) as monitor:
            portal_checks = await monitor._check_portals(portal_list)

        available_count = sum(1 for p in portal_checks if p.is_available)

        return {
            "total_portals": len(portal_checks),
            "available_portals": available_count,
            "unavailable_portals": len(portal_checks) - available_count,
            "checks": [
                {
                    "url": portal.url,
                    "is_available": portal.is_available,
                    "status_code": portal.status_code,
                    "response_time_ms": portal.response_time_ms,
                    "error_message": portal.error_message,
                    "timestamp": portal.timestamp.isoformat()
                }
                for portal in portal_checks
            ]
        }

    except Exception as e:
        logger.error(f"Error checking portal health: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error checking portal health: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    reload = os.getenv("API_RELOAD", "true").lower() == "true"

    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=reload,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
