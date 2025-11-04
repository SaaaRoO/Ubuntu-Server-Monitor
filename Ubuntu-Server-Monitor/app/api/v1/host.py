from fastapi import APIRouter, HTTPException
from app.models.host import HostDetails
from app.services.system_info import SystemInfoService

router = APIRouter(prefix="/host", tags=["Host"])


@router.get("/details", response_model=HostDetails, summary="Get host details")
async def get_host_details():
    """
    Get comprehensive host information including:
    - Hostname
    - OS Version
    - CPU information (model, count, cores)
    - Memory size
    - IP addresses
    - Network interfaces
    - Power status
    """
    try:
        return await SystemInfoService.get_host_details()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving host details: {str(e)}")


@router.get("/hostname", summary="Get hostname")
async def get_hostname():
    """Get system hostname."""
    try:
        return {"hostname": await SystemInfoService.get_hostname()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving hostname: {str(e)}")


@router.get("/version", summary="Get OS version")
async def get_version():
    """Get operating system version."""
    try:
        return {"version": await SystemInfoService.get_version()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving version: {str(e)}")


