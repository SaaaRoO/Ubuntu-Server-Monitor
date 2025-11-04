from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class NetworkMetrics(BaseModel):
    """Network metrics model."""
    tx_bytes: int = Field(..., description="Bytes transmitted")
    rx_bytes: int = Field(..., description="Bytes received")
    tx_rate: float = Field(..., description="Transmit rate (bytes/sec)")
    rx_rate: float = Field(..., description="Receive rate (bytes/sec)")


class CPUMetrics(BaseModel):
    """CPU metrics model."""
    utilization_percent: float = Field(..., description="CPU utilization percentage")
    per_core_utilization: List[float] = Field(..., description="Per-core CPU utilization")
    ready_time: float = Field(..., description="CPU ready time in seconds")


class MemoryMetrics(BaseModel):
    """Memory metrics model."""
    total_gb: float = Field(..., description="Total memory in GB")
    used_gb: float = Field(..., description="Used memory in GB")
    available_gb: float = Field(..., description="Available memory in GB")
    utilization_percent: float = Field(..., description="Memory utilization percentage")


class IOPSMetrics(BaseModel):
    """IOPS metrics model."""
    read_iops: float = Field(..., description="Read IOPS")
    write_iops: float = Field(..., description="Write IOPS")
    total_iops: float = Field(..., description="Total IOPS")


class SystemMetrics(BaseModel):
    """Complete system metrics response model."""
    cpu: CPUMetrics = Field(..., description="CPU metrics")
    memory: MemoryMetrics = Field(..., description="Memory metrics")
    network: NetworkMetrics = Field(..., description="Network metrics")
    iops: IOPSMetrics = Field(..., description="IOPS metrics")
    timestamp: datetime = Field(default_factory=datetime.now, description="Metrics timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "cpu": {
                    "utilization_percent": 45.5,
                    "per_core_utilization": [45.0, 46.0, 44.0, 47.0],
                    "ready_time": 0.1
                },
                "memory": {
                    "total_gb": 16.0,
                    "used_gb": 8.5,
                    "available_gb": 7.5,
                    "utilization_percent": 53.125
                },
                "network": {
                    "tx_bytes": 1024000,
                    "rx_bytes": 2048000,
                    "tx_rate": 51200.0,
                    "rx_rate": 102400.0
                },
                "iops": {
                    "read_iops": 150.5,
                    "write_iops": 75.2,
                    "total_iops": 225.7
                },
                "timestamp": "2024-01-01T12:00:00"
            }
        }


class MetricsHistory(BaseModel):
    """Historical metrics for graphing."""
    timestamps: List[datetime] = Field(..., description="Timestamps")
    cpu_utilization: List[float] = Field(..., description="CPU utilization history")
    memory_utilization: List[float] = Field(..., description="Memory utilization history")
    network_tx: List[int] = Field(..., description="Network TX bytes history")
    network_rx: List[int] = Field(..., description="Network RX bytes history")
    cpu_ready_time: List[float] = Field(..., description="CPU ready time history")
    iops: List[float] = Field(..., description="IOPS history")


