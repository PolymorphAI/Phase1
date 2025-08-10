"""
Cache Management API Routes

Endpoints for managing cache, performance monitoring, and system optimization.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
import asyncio
from datetime import datetime

from backend.services.cache_service import CacheService, get_cache_service

router = APIRouter(prefix="/cache", tags=["cache"])

# Initialize cache service
cache_service = CacheService()

class CacheStatsResponse(BaseModel):
    memory_cache: Dict[str, Any]
    disk_cache: Dict[str, Any]
    performance: Dict[str, Any]
    ttl_seconds: int

class PerformanceMetricsResponse(BaseModel):
    cache_hits: int
    cache_misses: int
    cache_hit_rate: Optional[float]
    total_requests: int
    average_response_time: float
    memory_usage: float
    cpu_usage: float
    memory_cache_size: int
    disk_cache_size: Optional[int]
    last_updated: str

@router.get("/stats", response_model=CacheStatsResponse)
async def get_cache_stats():
    """Get detailed cache statistics"""
    try:
        stats = cache_service.get_cache_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance", response_model=PerformanceMetricsResponse)
async def get_performance_metrics():
    """Get performance metrics"""
    try:
        await cache_service.update_performance_metrics()
        metrics = cache_service.get_performance_metrics()
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/clear")
async def clear_cache(service: Optional[str] = None):
    """Clear cache for specific service or all services"""
    try:
        await cache_service.clear_cache(service)
        return {
            "message": f"Cache cleared for {'all services' if not service else service}",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cleanup")
async def cleanup_expired_entries():
    """Manually trigger cleanup of expired cache entries"""
    try:
        await cache_service.cleanup_expired_entries()
        return {
            "message": "Cache cleanup completed",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def cache_health_check():
    """Health check for cache service"""
    try:
        stats = cache_service.get_cache_stats()
        
        # Determine health status
        memory_utilization = stats["memory_cache"]["utilization"]
        disk_utilization = stats["disk_cache"]["utilization"]
        
        status = "healthy"
        warnings = []
        
        if memory_utilization > 0.9:
            status = "warning"
            warnings.append("Memory cache utilization high")
        
        if disk_utilization > 0.9:
            status = "warning" 
            warnings.append("Disk cache utilization high")
        
        if stats["performance"]["memory_usage"] > 90:
            status = "critical"
            warnings.append("System memory usage critical")
        
        return {
            "status": status,
            "warnings": warnings,
            "cache_service": "active",
            "memory_utilization": memory_utilization,
            "disk_utilization": disk_utilization,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
