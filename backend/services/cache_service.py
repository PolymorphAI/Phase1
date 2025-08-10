"""
Cache and Performance Optimization Service

Provides caching, performance monitoring, and optimization for the backend services.
Implements multiple caching strategies and performance metrics.
"""

import logging
from typing import Dict, List, Optional, Any, Union, Callable
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import pickle
import hashlib
import time
from datetime import datetime, timedelta
from pathlib import Path
import weakref
from functools import wraps
import psutil
import threading

logger = logging.getLogger(__name__)

class CacheService:
    """Service for caching and performance optimization"""
    
    def __init__(self, 
                 max_memory_cache_size: int = 1000,
                 max_disk_cache_size: int = 10000,
                 cache_ttl_seconds: int = 3600,
                 enable_disk_cache: bool = True):
        
        self.max_memory_cache_size = max_memory_cache_size
        self.max_disk_cache_size = max_disk_cache_size
        self.cache_ttl_seconds = cache_ttl_seconds
        self.enable_disk_cache = enable_disk_cache
        
        # Memory cache (LRU-like)
        self.memory_cache = {}
        self.memory_cache_access = {}  # Track access times for LRU
        self.memory_cache_lock = threading.RLock()
        
        # Disk cache directory
        self.disk_cache_dir = Path("cache")
        self.disk_cache_dir.mkdir(exist_ok=True)
        
        # Performance metrics
        self.performance_metrics = {
            "cache_hits": 0,
            "cache_misses": 0,
            "total_requests": 0,
            "average_response_time": 0.0,
            "memory_usage": 0.0,
            "cpu_usage": 0.0
        }
        
        # Service-specific caches
        self.service_caches = {
            "naming": {},
            "descriptors": {},
            "conformers": {},
            "analytics": {},
            "search": {}
        }
        
        # Background cleanup task
        self.cleanup_task = None
        self.start_cleanup_task()
    
    def start_cleanup_task(self):
        """Start background cache cleanup task"""
        if self.cleanup_task is None:
            self.cleanup_task = asyncio.create_task(self._cleanup_loop())
    
    async def _cleanup_loop(self):
        """Background task to clean up expired cache entries"""
        while True:
            try:
                await asyncio.sleep(300)  # Run every 5 minutes
                await self.cleanup_expired_entries()
                await self.update_performance_metrics()
            except Exception as e:
                logger.error(f"Error in cache cleanup: {e}")
    
    def generate_cache_key(self, 
                          service: str,
                          method: str,
                          args: tuple = (),
                          kwargs: dict = None) -> str:
        """Generate a unique cache key"""
        kwargs = kwargs or {}
        
        # Create a string representation
        key_data = {
            "service": service,
            "method": method,
            "args": args,
            "kwargs": sorted(kwargs.items())
        }
        
        # Convert to JSON string for consistent hashing
        key_string = json.dumps(key_data, sort_keys=True, default=str)
        
        # Generate hash
        return hashlib.md5(key_string.encode()).hexdigest()
    
    async def get(self, 
                 service: str,
                 method: str,
                 args: tuple = (),
                 kwargs: dict = None) -> Optional[Any]:
        """Get cached result"""
        try:
            cache_key = self.generate_cache_key(service, method, args, kwargs)
            
            # Check memory cache first
            result = await self._get_from_memory_cache(cache_key)
            if result is not None:
                self.performance_metrics["cache_hits"] += 1
                return result
            
            # Check disk cache if enabled
            if self.enable_disk_cache:
                result = await self._get_from_disk_cache(cache_key)
                if result is not None:
                    # Store in memory cache for faster access
                    await self._store_in_memory_cache(cache_key, result)
                    self.performance_metrics["cache_hits"] += 1
                    return result
            
            self.performance_metrics["cache_misses"] += 1
            return None
            
        except Exception as e:
            logger.error(f"Error getting from cache: {e}")
            return None
    
    async def set(self,
                 service: str,
                 method: str,
                 result: Any,
                 args: tuple = (),
                 kwargs: dict = None,
                 ttl: Optional[int] = None) -> bool:
        """Store result in cache"""
        try:
            cache_key = self.generate_cache_key(service, method, args, kwargs)
            ttl = ttl or self.cache_ttl_seconds
            
            # Store in memory cache
            await self._store_in_memory_cache(cache_key, result, ttl)
            
            # Store in disk cache if enabled
            if self.enable_disk_cache:
                await self._store_in_disk_cache(cache_key, result, ttl)
            
            return True
            
        except Exception as e:
            logger.error(f"Error storing in cache: {e}")
            return False
    
    async def _get_from_memory_cache(self, cache_key: str) -> Optional[Any]:
        """Get from memory cache"""
        try:
            with self.memory_cache_lock:
                if cache_key in self.memory_cache:
                    cache_entry = self.memory_cache[cache_key]
                    
                    # Check if expired
                    if cache_entry["expires_at"] > datetime.now():
                        self.memory_cache_access[cache_key] = datetime.now()
                        return cache_entry["data"]
                    else:
                        # Remove expired entry
                        del self.memory_cache[cache_key]
                        if cache_key in self.memory_cache_access:
                            del self.memory_cache_access[cache_key]
                
                return None
                
        except Exception as e:
            logger.error(f"Error getting from memory cache: {e}")
            return None
    
    async def _store_in_memory_cache(self, 
                                   cache_key: str, 
                                   data: Any,
                                   ttl: int = None) -> bool:
        """Store in memory cache"""
        try:
            ttl = ttl or self.cache_ttl_seconds
            
            with self.memory_cache_lock:
                # Check cache size and remove LRU entries if needed
                while len(self.memory_cache) >= self.max_memory_cache_size:
                    await self._remove_lru_memory_entry()
                
                # Store new entry
                self.memory_cache[cache_key] = {
                    "data": data,
                    "created_at": datetime.now(),
                    "expires_at": datetime.now() + timedelta(seconds=ttl)
                }
                self.memory_cache_access[cache_key] = datetime.now()
                
                return True
                
        except Exception as e:
            logger.error(f"Error storing in memory cache: {e}")
            return False
    
    async def _remove_lru_memory_entry(self):
        """Remove least recently used memory cache entry"""
        try:
            if not self.memory_cache_access:
                return
            
            # Find LRU entry
            lru_key = min(self.memory_cache_access.items(), key=lambda x: x[1])[0]
            
            # Remove from both caches
            if lru_key in self.memory_cache:
                del self.memory_cache[lru_key]
            if lru_key in self.memory_cache_access:
                del self.memory_cache_access[lru_key]
                
        except Exception as e:
            logger.error(f"Error removing LRU entry: {e}")
    
    async def _get_from_disk_cache(self, cache_key: str) -> Optional[Any]:
        """Get from disk cache"""
        try:
            cache_file = self.disk_cache_dir / f"{cache_key}.pkl"
            
            if cache_file.exists():
                with open(cache_file, 'rb') as f:
                    cache_entry = pickle.load(f)
                
                # Check if expired
                if cache_entry["expires_at"] > datetime.now():
                    return cache_entry["data"]
                else:
                    # Remove expired file
                    cache_file.unlink()
                    
            return None
            
        except Exception as e:
            logger.error(f"Error getting from disk cache: {e}")
            return None
    
    async def _store_in_disk_cache(self, 
                                 cache_key: str, 
                                 data: Any,
                                 ttl: int = None) -> bool:
        """Store in disk cache"""
        try:
            ttl = ttl or self.cache_ttl_seconds
            
            # Check disk cache size
            await self._cleanup_disk_cache_if_needed()
            
            cache_file = self.disk_cache_dir / f"{cache_key}.pkl"
            cache_entry = {
                "data": data,
                "created_at": datetime.now(),
                "expires_at": datetime.now() + timedelta(seconds=ttl)
            }
            
            with open(cache_file, 'wb') as f:
                pickle.dump(cache_entry, f)
                
            return True
            
        except Exception as e:
            logger.error(f"Error storing in disk cache: {e}")
            return False
    
    async def _cleanup_disk_cache_if_needed(self):
        """Clean up disk cache if it exceeds size limit"""
        try:
            cache_files = list(self.disk_cache_dir.glob("*.pkl"))
            
            if len(cache_files) >= self.max_disk_cache_size:
                # Sort by modification time and remove oldest
                cache_files.sort(key=lambda x: x.stat().st_mtime)
                
                # Remove 10% of oldest files
                remove_count = max(1, len(cache_files) // 10)
                for cache_file in cache_files[:remove_count]:
                    cache_file.unlink()
                    
        except Exception as e:
            logger.error(f"Error cleaning up disk cache: {e}")
    
    async def cleanup_expired_entries(self):
        """Remove all expired cache entries"""
        try:
            # Clean memory cache
            with self.memory_cache_lock:
                expired_keys = []
                current_time = datetime.now()
                
                for key, entry in self.memory_cache.items():
                    if entry["expires_at"] <= current_time:
                        expired_keys.append(key)
                
                for key in expired_keys:
                    del self.memory_cache[key]
                    if key in self.memory_cache_access:
                        del self.memory_cache_access[key]
            
            # Clean disk cache
            if self.enable_disk_cache:
                cache_files = list(self.disk_cache_dir.glob("*.pkl"))
                current_time = datetime.now()
                
                for cache_file in cache_files:
                    try:
                        with open(cache_file, 'rb') as f:
                            cache_entry = pickle.load(f)
                        
                        if cache_entry["expires_at"] <= current_time:
                            cache_file.unlink()
                    except Exception as e:
                        # If we can't read the file, delete it
                        logger.warning(f"Removing corrupted cache file {cache_file}: {e}")
                        cache_file.unlink()
            
            logger.info("Cache cleanup completed")
            
        except Exception as e:
            logger.error(f"Error cleaning up cache: {e}")
    
    async def clear_cache(self, service: str = None):
        """Clear cache for specific service or all caches"""
        try:
            if service:
                # Clear service-specific cache
                with self.memory_cache_lock:
                    keys_to_remove = []
                    for key in self.memory_cache.keys():
                        if key.startswith(service):
                            keys_to_remove.append(key)
                    
                    for key in keys_to_remove:
                        del self.memory_cache[key]
                        if key in self.memory_cache_access:
                            del self.memory_cache_access[key]
                
                # Clear service-specific files
                if self.enable_disk_cache:
                    cache_files = list(self.disk_cache_dir.glob(f"{service}_*.pkl"))
                    for cache_file in cache_files:
                        cache_file.unlink()
            else:
                # Clear all caches
                with self.memory_cache_lock:
                    self.memory_cache.clear()
                    self.memory_cache_access.clear()
                
                if self.enable_disk_cache:
                    cache_files = list(self.disk_cache_dir.glob("*.pkl"))
                    for cache_file in cache_files:
                        cache_file.unlink()
            
            logger.info(f"Cache cleared for {'all services' if not service else service}")
            
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
    
    async def update_performance_metrics(self):
        """Update performance metrics"""
        try:
            # Update cache hit rate
            total_requests = self.performance_metrics["cache_hits"] + self.performance_metrics["cache_misses"]
            if total_requests > 0:
                hit_rate = self.performance_metrics["cache_hits"] / total_requests
                self.performance_metrics["cache_hit_rate"] = hit_rate
            
            # Update system metrics
            self.performance_metrics["memory_usage"] = psutil.virtual_memory().percent
            self.performance_metrics["cpu_usage"] = psutil.cpu_percent()
            
            # Update cache size
            with self.memory_cache_lock:
                self.performance_metrics["memory_cache_size"] = len(self.memory_cache)
            
            if self.enable_disk_cache:
                cache_files = list(self.disk_cache_dir.glob("*.pkl"))
                self.performance_metrics["disk_cache_size"] = len(cache_files)
                
                # Calculate disk usage
                total_size = sum(f.stat().st_size for f in cache_files)
                self.performance_metrics["disk_cache_size_mb"] = total_size / (1024 * 1024)
            
            self.performance_metrics["last_updated"] = datetime.now().isoformat()
            
        except Exception as e:
            logger.error(f"Error updating performance metrics: {e}")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return self.performance_metrics.copy()
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get detailed cache statistics"""
        with self.memory_cache_lock:
            memory_cache_size = len(self.memory_cache)
        
        disk_cache_size = 0
        disk_cache_size_mb = 0.0
        
        if self.enable_disk_cache:
            cache_files = list(self.disk_cache_dir.glob("*.pkl"))
            disk_cache_size = len(cache_files)
            disk_cache_size_mb = sum(f.stat().st_size for f in cache_files) / (1024 * 1024)
        
        return {
            "memory_cache": {
                "size": memory_cache_size,
                "max_size": self.max_memory_cache_size,
                "utilization": memory_cache_size / self.max_memory_cache_size
            },
            "disk_cache": {
                "enabled": self.enable_disk_cache,
                "size": disk_cache_size,
                "max_size": self.max_disk_cache_size,
                "utilization": disk_cache_size / self.max_disk_cache_size if self.enable_disk_cache else 0,
                "size_mb": disk_cache_size_mb
            },
            "performance": self.performance_metrics,
            "ttl_seconds": self.cache_ttl_seconds
        }

# Decorator for automatic caching
def cached(service: str, 
          method: str = None, 
          ttl: int = None,
          cache_service: CacheService = None):
    """Decorator to automatically cache function results"""
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            nonlocal cache_service
            
            # Use global cache service if not provided
            if cache_service is None:
                # This would be set by the application
                cache_service = getattr(wrapper, '_cache_service', None)
                if cache_service is None:
                    # No caching available, execute function directly
                    return await func(*args, **kwargs)
            
            # Generate method name if not provided
            func_method = method or func.__name__
            
            # Try to get from cache
            start_time = time.time()
            cached_result = await cache_service.get(service, func_method, args, kwargs)
            
            if cached_result is not None:
                return cached_result
            
            # Execute function and cache result
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Update performance metrics
            cache_service.performance_metrics["total_requests"] += 1
            cache_service.performance_metrics["average_response_time"] = (
                (cache_service.performance_metrics["average_response_time"] * 
                 (cache_service.performance_metrics["total_requests"] - 1) + execution_time) /
                cache_service.performance_metrics["total_requests"]
            )
            
            # Cache the result
            await cache_service.set(service, func_method, result, args, kwargs, ttl)
            
            return result
        
        return wrapper
    return decorator

# Global cache service instance
_global_cache_service = None

def get_cache_service() -> Optional[CacheService]:
    """Get the global cache service instance"""
    return _global_cache_service

def set_cache_service(cache_service: CacheService):
    """Set the global cache service instance"""
    global _global_cache_service
    _global_cache_service = cache_service

# Performance monitoring decorator
def monitor_performance(func):
    """Decorator to monitor function performance"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        try:
            result = await func(*args, **kwargs)
            success = True
            error = None
        except Exception as e:
            result = None
            success = False
            error = str(e)
            raise
        finally:
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            
            execution_time = end_time - start_time
            memory_delta = end_memory - start_memory
            
            # Log performance metrics
            logger.info(f"Performance: {func.__name__} - "
                       f"Time: {execution_time:.3f}s, "
                       f"Memory: {memory_delta:+.1f}MB, "
                       f"Success: {success}")
            
            # Store in cache service if available
            cache_service = get_cache_service()
            if cache_service:
                metrics = cache_service.performance_metrics
                metrics.setdefault("function_stats", {})
                metrics["function_stats"].setdefault(func.__name__, {
                    "calls": 0,
                    "total_time": 0.0,
                    "total_memory": 0.0,
                    "errors": 0
                })
                
                func_stats = metrics["function_stats"][func.__name__]
                func_stats["calls"] += 1
                func_stats["total_time"] += execution_time
                func_stats["total_memory"] += memory_delta
                func_stats["avg_time"] = func_stats["total_time"] / func_stats["calls"]
                func_stats["avg_memory"] = func_stats["total_memory"] / func_stats["calls"]
                
                if not success:
                    func_stats["errors"] += 1
        
        return result
    
    return wrapper
