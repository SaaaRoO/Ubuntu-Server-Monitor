from fastapi import APIRouter, HTTPException
from app.models.metrics import SystemMetrics, MetricsHistory
from app.services.metrics_collector import metrics_collector

router = APIRouter(prefix="/metrics", tags=["Metrics"])


@router.get("/system", response_model=SystemMetrics, summary="Get system metrics")
async def get_system_metrics():
    """
    Get current system metrics including:
    - CPU utilization and ready time
    - Memory utilization
    - Network TX/RX rates
    - IOPS (read/write)
    """
    try:
        return await metrics_collector.get_system_metrics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving metrics: {str(e)}")


@router.get("/history", response_model=MetricsHistory, summary="Get metrics history")
async def get_metrics_history():
    """
    Get historical metrics data for graphing.
    Returns the last 100 data points for each metric.
    """
    try:
        return await metrics_collector.get_metrics_history()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving metrics history: {str(e)}")


@router.get("/cpu", summary="Get CPU metrics")
async def get_cpu_metrics():
    """Get CPU-specific metrics."""
    try:
        metrics = await metrics_collector.get_system_metrics()
        return metrics.cpu
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving CPU metrics: {str(e)}")


@router.get("/memory", summary="Get memory metrics")
async def get_memory_metrics():
    """Get memory-specific metrics."""
    try:
        metrics = await metrics_collector.get_system_metrics()
        return metrics.memory
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving memory metrics: {str(e)}")


@router.get("/network", summary="Get network metrics")
async def get_network_metrics():
    """Get network-specific metrics."""
    try:
        metrics = await metrics_collector.get_system_metrics()
        return metrics.network
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving network metrics: {str(e)}")


@router.get("/iops", summary="Get IOPS metrics")
async def get_iops_metrics():
    """Get IOPS (Input/Output Operations Per Second) metrics."""
    try:
        metrics = await metrics_collector.get_system_metrics()
        return metrics.iops
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving IOPS metrics: {str(e)}")


