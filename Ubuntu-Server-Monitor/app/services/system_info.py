import platform
import socket
import subprocess
import psutil
from typing import Optional
from app.models.host import HostDetails, CPUInfo, NetworkInterface
from app.utils.cache import cache, cached


class SystemInfoService:
    """Service for gathering system information."""
    
    @staticmethod
    @cached(ttl=30)  # Cache for 30 seconds
    async def get_hostname() -> str:
        """Get system hostname."""
        return socket.gethostname()
    
    @staticmethod
    @cached(ttl=30)
    async def get_version() -> str:
        """Get OS version."""
        try:
            result = subprocess.run(
                ['lsb_release', '-d'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                _, sep, value = result.stdout.partition(':')
                if sep:
                    return value.strip()
        except Exception:
            pass
        
        # Fallback
        return f"{platform.system()} {platform.release()}"
    
    @staticmethod
    @cached(ttl=60)
    async def get_cpu_info() -> CPUInfo:
        """Get CPU information."""
        try:
            # Get CPU model
            with open('/proc/cpuinfo', 'r') as f:
                cpuinfo = f.read()
            
            # Extract model name
            model = "Unknown"
            for line in cpuinfo.split('\n'):
                if 'model name' in line.lower():
                    _, sep, value = line.partition(':')
                    if sep:
                        model = value.strip()
                    break
            
            # Get physical CPU count
            physical_cpus = len(set(
                line.partition(':')[2].strip()
                for line in cpuinfo.split('\n')
                if 'physical id' in line.lower() and ':' in line
            )) or 1
            
            # Get cores per CPU
            logical_cores = psutil.cpu_count(logical=False)
            cores_per_cpu = (logical_cores // physical_cpus) if logical_cores is not None else 1
            
            # Total cores
            total_cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
            
            return CPUInfo(
                model=model,
                count=physical_cpus,
                cores_per_cpu=cores_per_cpu,
                total_cores=total_cores
            )
        except Exception as e:
            # Fallback
            return CPUInfo(
                model=platform.processor() or "Unknown",
                count=1,
                cores_per_cpu=psutil.cpu_count(logical=False) or 1,
                total_cores=psutil.cpu_count()
            )
    
    @staticmethod
    @cached(ttl=30)
    async def get_memory_size() -> float:
        """Get physical memory size in GB."""
        memory = psutil.virtual_memory()
        return round(memory.total / (1024 ** 3), 2)
    
    @staticmethod
    @cached(ttl=30)
    async def get_network_interfaces() -> list[NetworkInterface]:
        """Get network interfaces information."""
        interfaces = []
        
        try:
            net_if_addrs = psutil.net_if_addrs()
            net_if_stats = psutil.net_if_stats()
            
            for interface_name, addrs in net_if_addrs.items():
                # Skip loopback
                if interface_name == 'lo':
                    continue
                
                ip_address = None
                netmask = None
                mac_address = None
                
                for addr in addrs:
                    if addr.family == socket.AF_INET:  # IPv4
                        ip_address = addr.address
                        netmask = addr.netmask
                    elif addr.family == psutil.AF_LINK:  # MAC
                        mac_address = addr.address
                
                is_up = net_if_stats.get(interface_name).isup if interface_name in net_if_stats else False
                
                interfaces.append(NetworkInterface(
                    name=interface_name,
                    ip_address=ip_address,
                    netmask=netmask,
                    mac_address=mac_address,
                    is_up=is_up
                ))
        except Exception:
            pass
        
        return interfaces
    
    @staticmethod
    @cached(ttl=30)
    async def get_host_ip() -> Optional[str]:
        """Get primary host IP address."""
        try:
            # Connect to a remote address to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                s.connect(('8.8.8.8', 80))
                ip = s.getsockname()[0]
            finally:
                s.close()
            return ip
        except Exception:
            # Fallback: get first non-loopback IP
            interfaces = await SystemInfoService.get_network_interfaces()
            for iface in interfaces:
                if iface.ip_address and iface.is_up:
                    return iface.ip_address
            return None
    
    @staticmethod
    @cached(ttl=30)
    async def get_management_ip() -> Optional[str]:
        """Get management IP (could be same as host IP or different)."""
        # In a real scenario, this might be configured or detected differently
        return await SystemInfoService.get_host_ip()
    
    @staticmethod
    @cached(ttl=10)
    async def get_power_status() -> str:
        """Get power status."""
        try:
            # Check if system is running (basic check)
            if psutil.boot_time():
                return "Running"
        except Exception:
            pass
        return "Unknown"
    
    @staticmethod
    async def get_host_details() -> HostDetails:
        """Get complete host details."""
        hostname = await SystemInfoService.get_hostname()
        version = await SystemInfoService.get_version()
        cpu = await SystemInfoService.get_cpu_info()
        memory_size = await SystemInfoService.get_memory_size()
        management_ip = await SystemInfoService.get_management_ip()
        host_ip = await SystemInfoService.get_host_ip()
        interfaces = await SystemInfoService.get_network_interfaces()
        power_status = await SystemInfoService.get_power_status()
        
        return HostDetails(
            hostname=hostname,
            version=version,
            cpu=cpu,
            memory_size_gb=memory_size,
            management_ip=management_ip,
            host_ip=host_ip,
            network_interfaces=interfaces,
            power_status=power_status
        )


