from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class CPUInfo(BaseModel):
    """CPU information model."""
    model: str = Field(..., description="CPU model name")
    count: int = Field(..., description="Number of physical CPUs")
    cores_per_cpu: int = Field(..., description="Number of cores per CPU")
    total_cores: int = Field(..., description="Total number of cores")


class NetworkInterface(BaseModel):
    """Network interface information model."""
    name: str = Field(..., description="Interface name")
    ip_address: Optional[str] = Field(None, description="IP address")
    netmask: Optional[str] = Field(None, description="Netmask")
    mac_address: Optional[str] = Field(None, description="MAC address")
    is_up: bool = Field(..., description="Interface status")


class HostDetails(BaseModel):
    """Host details response model."""
    hostname: str = Field(..., description="Host name")
    version: str = Field(..., description="OS version")
    cpu: CPUInfo = Field(..., description="CPU information")
    memory_size_gb: float = Field(..., description="Physical memory size in GB")
    management_ip: Optional[str] = Field(None, description="Management IP address")
    host_ip: Optional[str] = Field(None, description="Host IP address")
    network_interfaces: List[NetworkInterface] = Field(..., description="Network interfaces")
    power_status: str = Field(..., description="Power status")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "hostname": "ubuntu-server",
                "version": "22.04.3 LTS",
                "cpu": {
                    "model": "Intel Core i7-8700K",
                    "count": 1,
                    "cores_per_cpu": 6,
                    "total_cores": 6
                },
                "memory_size_gb": 16.0,
                "management_ip": "192.168.1.100",
                "host_ip": "192.168.1.101",
                "network_interfaces": [
                    {
                        "name": "eth0",
                        "ip_address": "192.168.1.101",
                        "netmask": "255.255.255.0",
                        "mac_address": "00:11:22:33:44:55",
                        "is_up": True
                    }
                ],
                "power_status": "Running",
                "timestamp": "2024-01-01T12:00:00"
            }
        }


