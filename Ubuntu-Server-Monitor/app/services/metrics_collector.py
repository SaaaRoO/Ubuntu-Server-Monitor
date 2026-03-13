import psutil
from typing import Dict
from datetime import datetime, timedelta
from collections import deque
from app.models.metrics import (
    SystemMetrics, CPUMetrics, MemoryMetrics,
    NetworkMetrics, IOPSMetrics, MetricsHistory
)
from app.utils.cache import cache


class MetricsCollector:
    """Service for collecting system metrics."""
    
    def __init__(self):
        self._history: Dict[str, deque] = {
            'timestamps': deque(maxlen=100),
            'cpu_utilization': deque(maxlen=100),
            'memory_utilization': deque(maxlen=100),
            'network_tx': deque(maxlen=100),
            'network_rx': deque(maxlen=100),
            'cpu_ready_time': deque(maxlen=100),
            'iops': deque(maxlen=100),
        }
        self._last_network_io = psutil.net_io_counters()
        self._last_disk_io = psutil.disk_io_counters()
        self._last_network_time = datetime.now()
        self._last_disk_time = datetime.now()
    
    async def get_cpu_metrics(self) -> CPUMetrics:
        """Get CPU metrics."""
        # CPU utilization
        cpu_percent = psutil.cpu_percent(interval=0.1)
        per_core = psutil.cpu_percent(interval=0.1, percpu=True)
        
        # CPU ready time (simulated - in real systems this comes from kernel stats)
        # For Linux, we can estimate from load average
        load_avg = psutil.getloadavg()
        cpu_ready_time = max(0, load_avg[0] - len(per_core)) * 0.1
        
        return CPUMetrics(
            utilization_percent=round(cpu_percent, 2),
            per_core_utilization=[round(core, 2) for core in per_core],
            ready_time=round(cpu_ready_time, 2)
        )
    
    async def get_memory_metrics(self) -> MemoryMetrics:
        """Get memory metrics."""
        memory = psutil.virtual_memory()
        
        return MemoryMetrics(
            total_gb=round(memory.total / (1024 ** 3), 2),
            used_gb=round(memory.used / (1024 ** 3), 2),
            available_gb=round(memory.available / (1024 ** 3), 2),
            utilization_percent=round(memory.percent, 2)
        )
    
    async def get_network_metrics(self) -> NetworkMetrics:
        """Get network metrics."""
        current_io = psutil.net_io_counters()
        current_time = datetime.now()
        
        # Calculate rates
        time_delta = (current_time - self._last_network_time).total_seconds()
        if time_delta > 0:
            tx_rate = (current_io.bytes_sent - self._last_network_io.bytes_sent) / time_delta
            rx_rate = (current_io.bytes_recv - self._last_network_io.bytes_recv) / time_delta
        else:
            tx_rate = 0.0
            rx_rate = 0.0
        
        self._last_network_io = current_io
        self._last_network_time = current_time
        
        return NetworkMetrics(
            tx_bytes=current_io.bytes_sent,
            rx_bytes=current_io.bytes_recv,
            tx_rate=round(tx_rate, 2),
            rx_rate=round(rx_rate, 2)
        )
    
    async def get_iops_metrics(self) -> IOPSMetrics:
        """Get IOPS metrics."""
        current_io = psutil.disk_io_counters()
        current_time = datetime.now()
        
        if current_io is None:
            return IOPSMetrics(
                read_iops=0.0,
                write_iops=0.0,
                total_iops=0.0
            )
        
        # Calculate IOPS
        time_delta = (current_time - self._last_disk_time).total_seconds()
        if time_delta > 0 and self._last_disk_io is not None:
            read_iops = (current_io.read_count - self._last_disk_io.read_count) / time_delta
            write_iops = (current_io.write_count - self._last_disk_io.write_count) / time_delta
        else:
            read_iops = 0.0
            write_iops = 0.0
        
        self._last_disk_io = current_io
        self._last_disk_time = current_time
        
        return IOPSMetrics(
            read_iops=round(read_iops, 2),
            write_iops=round(write_iops, 2),
            total_iops=round(read_iops + write_iops, 2)
        )
    
    async def get_system_metrics(self) -> SystemMetrics:
        """Get complete system metrics."""
        cpu = await self.get_cpu_metrics()
        memory = await self.get_memory_metrics()
        network = await self.get_network_metrics()
        iops = await self.get_iops_metrics()
        
        # Update history
        now = datetime.now()
        self._history['timestamps'].append(now)
        self._history['cpu_utilization'].append(cpu.utilization_percent)
        self._history['memory_utilization'].append(memory.utilization_percent)
        self._history['network_tx'].append(network.tx_bytes)
        self._history['network_rx'].append(network.rx_bytes)
        self._history['cpu_ready_time'].append(cpu.ready_time)
        self._history['iops'].append(iops.total_iops)
        
        return SystemMetrics(
            cpu=cpu,
            memory=memory,
            network=network,
            iops=iops
        )
    
    async def get_metrics_history(self) -> MetricsHistory:
        """Get metrics history for graphing."""
        return MetricsHistory(
            timestamps=list(self._history['timestamps']),
            cpu_utilization=list(self._history['cpu_utilization']),
            memory_utilization=list(self._history['memory_utilization']),
            network_tx=list(self._history['network_tx']),
            network_rx=list(self._history['network_rx']),
            cpu_ready_time=list(self._history['cpu_ready_time']),
            iops=list(self._history['iops'])
        )


# Global metrics collector instance
metrics_collector = MetricsCollector()


