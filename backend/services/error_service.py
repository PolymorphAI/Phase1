"""
Error Handling and Logging Service

Comprehensive error handling, logging, and monitoring for the backend services.
"""

import logging
import logging.handlers
import traceback
import sys
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from pathlib import Path
import json
import functools
from enum import Enum
import uuid
import asyncio
from concurrent.futures import ThreadPoolExecutor

class ErrorLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class ErrorCategory(Enum):
    VALIDATION = "validation"
    COMPUTATION = "computation"
    NETWORK = "network"
    SYSTEM = "system"
    USER_INPUT = "user_input"
    EXTERNAL_API = "external_api"
    DATABASE = "database"
    UNKNOWN = "unknown"

class ErrorReport:
    def __init__(self,
                 error_id: str,
                 level: ErrorLevel,
                 category: ErrorCategory,
                 message: str,
                 service: str,
                 method: str = None,
                 exception: Exception = None,
                 context: Dict[str, Any] = None,
                 timestamp: datetime = None):
        
        self.error_id = error_id
        self.level = level
        self.category = category
        self.message = message
        self.service = service
        self.method = method or "unknown"
        self.exception = exception
        self.context = context or {}
        self.timestamp = timestamp or datetime.now()
        self.traceback_str = None
        
        if exception:
            self.traceback_str = traceback.format_exception(
                type(exception), exception, exception.__traceback__
            )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "error_id": self.error_id,
            "level": self.level.value,
            "category": self.category.value,
            "message": self.message,
            "service": self.service,
            "method": self.method,
            "timestamp": self.timestamp.isoformat(),
            "context": self.context,
            "exception_type": type(self.exception).__name__ if self.exception else None,
            "exception_message": str(self.exception) if self.exception else None,
            "traceback": self.traceback_str
        }

class ErrorService:
    """Service for comprehensive error handling and logging"""
    
    def __init__(self, 
                 log_level: str = "INFO",
                 log_to_file: bool = True,
                 log_file_path: str = "logs/backend.log",
                 max_log_size: int = 10 * 1024 * 1024,  # 10MB
                 max_log_files: int = 5,
                 enable_error_reporting: bool = True):
        
        self.log_level = getattr(logging, log_level.upper())
        self.log_to_file = log_to_file
        self.log_file_path = Path(log_file_path)
        self.max_log_size = max_log_size
        self.max_log_files = max_log_files
        self.enable_error_reporting = enable_error_reporting
        
        # Error tracking
        self.error_reports = []
        self.error_stats = {
            "total_errors": 0,
            "errors_by_level": {},
            "errors_by_category": {},
            "errors_by_service": {},
            "recent_errors": []
        }
        
        # Rate limiting
        self.error_rate_limits = {}
        
        # Setup logging
        self.setup_logging()
        
        # Background cleanup
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.cleanup_task = None
        self.start_cleanup_task()
    
    def setup_logging(self):
        """Setup comprehensive logging configuration"""
        # Create logs directory
        self.log_file_path.parent.mkdir(exist_ok=True)
        
        # Configure root logger
        self.logger = logging.getLogger("polymer_backend")
        self.logger.setLevel(self.log_level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler with rotation
        if self.log_to_file:
            file_handler = logging.handlers.RotatingFileHandler(
                self.log_file_path,
                maxBytes=self.max_log_size,
                backupCount=self.max_log_files
            )
            file_handler.setLevel(self.log_level)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
        
        # JSON error handler for structured logging
        json_handler = logging.handlers.RotatingFileHandler(
            self.log_file_path.parent / "errors.json",
            maxBytes=self.max_log_size,
            backupCount=self.max_log_files
        )
        json_handler.setLevel(logging.ERROR)
        json_formatter = self.JSONFormatter()
        json_handler.setFormatter(json_formatter)
        self.logger.addHandler(json_handler)
    
    class JSONFormatter(logging.Formatter):
        """JSON formatter for structured error logging"""
        
        def format(self, record):
            log_entry = {
                "timestamp": datetime.fromtimestamp(record.created).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
                "process": record.process,
                "thread": record.thread
            }
            
            if record.exc_info:
                log_entry["exception"] = {
                    "type": record.exc_info[0].__name__,
                    "message": str(record.exc_info[1]),
                    "traceback": traceback.format_exception(*record.exc_info)
                }
            
            return json.dumps(log_entry)
    
    def start_cleanup_task(self):
        """Start background cleanup task"""
        if self.cleanup_task is None:
            self.cleanup_task = asyncio.create_task(self._cleanup_loop())
    
    async def _cleanup_loop(self):
        """Background task to clean up old error reports"""
        while True:
            try:
                await asyncio.sleep(3600)  # Run every hour
                await self.cleanup_old_errors()
            except Exception as e:
                self.logger.error(f"Error in cleanup loop: {e}")
    
    async def cleanup_old_errors(self, max_age_hours: int = 24):
        """Clean up error reports older than specified hours"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
            
            # Remove old error reports
            old_count = len(self.error_reports)
            self.error_reports = [
                report for report in self.error_reports 
                if report.timestamp > cutoff_time
            ]
            removed_count = old_count - len(self.error_reports)
            
            if removed_count > 0:
                self.logger.info(f"Cleaned up {removed_count} old error reports")
            
            # Clean up rate limits
            self.error_rate_limits = {
                key: times for key, times in self.error_rate_limits.items()
                if any(t > cutoff_time for t in times)
            }
            
        except Exception as e:
            self.logger.error(f"Error in cleanup_old_errors: {e}")
    
    def should_rate_limit(self, 
                         service: str, 
                         method: str, 
                         max_errors: int = 10,
                         time_window_minutes: int = 5) -> bool:
        """Check if error reporting should be rate limited"""
        try:
            key = f"{service}:{method}"
            current_time = datetime.now()
            cutoff_time = current_time - timedelta(minutes=time_window_minutes)
            
            # Initialize if not exists
            if key not in self.error_rate_limits:
                self.error_rate_limits[key] = []
            
            # Remove old timestamps
            self.error_rate_limits[key] = [
                t for t in self.error_rate_limits[key] if t > cutoff_time
            ]
            
            # Check if limit exceeded
            if len(self.error_rate_limits[key]) >= max_errors:
                return True
            
            # Add current timestamp
            self.error_rate_limits[key].append(current_time)
            return False
            
        except Exception as e:
            self.logger.error(f"Error in rate limiting check: {e}")
            return False
    
    async def report_error(self,
                          level: ErrorLevel,
                          category: ErrorCategory,
                          message: str,
                          service: str,
                          method: str = None,
                          exception: Exception = None,
                          context: Dict[str, Any] = None,
                          skip_rate_limit: bool = False) -> str:
        """Report an error and return error ID"""
        try:
            # Generate unique error ID
            error_id = str(uuid.uuid4())
            
            # Check rate limiting
            if not skip_rate_limit and self.should_rate_limit(service, method or "unknown"):
                self.logger.warning(f"Rate limiting error reports for {service}:{method}")
                return error_id
            
            # Create error report
            error_report = ErrorReport(
                error_id=error_id,
                level=level,
                category=category,
                message=message,
                service=service,
                method=method,
                exception=exception,
                context=context
            )
            
            # Store error report
            if self.enable_error_reporting:
                self.error_reports.append(error_report)
                
                # Update statistics
                self.error_stats["total_errors"] += 1
                
                level_key = level.value
                self.error_stats["errors_by_level"][level_key] = \
                    self.error_stats["errors_by_level"].get(level_key, 0) + 1
                
                category_key = category.value
                self.error_stats["errors_by_category"][category_key] = \
                    self.error_stats["errors_by_category"].get(category_key, 0) + 1
                
                self.error_stats["errors_by_service"][service] = \
                    self.error_stats["errors_by_service"].get(service, 0) + 1
                
                # Keep recent errors (last 50)
                self.error_stats["recent_errors"].append(error_report.to_dict())
                if len(self.error_stats["recent_errors"]) > 50:
                    self.error_stats["recent_errors"].pop(0)
            
            # Log the error
            log_level = getattr(logging, level.value)
            if exception:
                self.logger.log(log_level, f"[{service}:{method}] {message}", 
                               exc_info=exception, extra={"context": context})
            else:
                self.logger.log(log_level, f"[{service}:{method}] {message}",
                               extra={"context": context})
            
            return error_id
            
        except Exception as e:
            # Fallback logging if error service fails
            self.logger.critical(f"Error service failure: {e}")
            return "error_service_failure"
    
    def get_error_report(self, error_id: str) -> Optional[ErrorReport]:
        """Get error report by ID"""
        for report in self.error_reports:
            if report.error_id == error_id:
                return report
        return None
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics"""
        stats = self.error_stats.copy()
        stats["last_updated"] = datetime.now().isoformat()
        stats["total_stored_reports"] = len(self.error_reports)
        return stats
    
    def get_recent_errors(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent error reports"""
        recent_reports = sorted(
            self.error_reports,
            key=lambda x: x.timestamp,
            reverse=True
        )[:limit]
        
        return [report.to_dict() for report in recent_reports]
    
    def get_errors_by_service(self, service: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent errors for specific service"""
        service_errors = [
            report for report in self.error_reports 
            if report.service == service
        ]
        
        service_errors = sorted(
            service_errors,
            key=lambda x: x.timestamp,
            reverse=True
        )[:limit]
        
        return [report.to_dict() for report in service_errors]

# Decorator for automatic error handling
def handle_errors(service: str,
                 method: str = None,
                 category: ErrorCategory = ErrorCategory.UNKNOWN,
                 reraise: bool = True,
                 error_service: ErrorService = None):
    """Decorator for automatic error handling and reporting"""
    
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            func_method = method or func.__name__
            
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                # Determine error level
                if isinstance(e, (ValueError, TypeError)):
                    level = ErrorLevel.WARNING
                    error_category = ErrorCategory.VALIDATION
                elif isinstance(e, (ConnectionError, TimeoutError)):
                    level = ErrorLevel.ERROR
                    error_category = ErrorCategory.NETWORK
                else:
                    level = ErrorLevel.ERROR
                    error_category = category
                
                # Report error
                if error_service:
                    context = {
                        "function": func.__name__,
                        "args_count": len(args),
                        "kwargs_keys": list(kwargs.keys())
                    }
                    
                    await error_service.report_error(
                        level=level,
                        category=error_category,
                        message=f"Error in {func_method}: {str(e)}",
                        service=service,
                        method=func_method,
                        exception=e,
                        context=context
                    )
                
                if reraise:
                    raise
                else:
                    return None
        
        return wrapper
    return decorator

# Global error service instance
_global_error_service = None

def get_error_service() -> Optional[ErrorService]:
    """Get the global error service instance"""
    return _global_error_service

def set_error_service(error_service: ErrorService):
    """Set the global error service instance"""
    global _global_error_service
    _global_error_service = error_service

# Utility functions for common error scenarios
async def log_validation_error(message: str, service: str, context: Dict[str, Any] = None):
    """Log a validation error"""
    error_service = get_error_service()
    if error_service:
        await error_service.report_error(
            level=ErrorLevel.WARNING,
            category=ErrorCategory.VALIDATION,
            message=message,
            service=service,
            context=context
        )

async def log_computation_error(message: str, service: str, exception: Exception = None, context: Dict[str, Any] = None):
    """Log a computation error"""
    error_service = get_error_service()
    if error_service:
        await error_service.report_error(
            level=ErrorLevel.ERROR,
            category=ErrorCategory.COMPUTATION,
            message=message,
            service=service,
            exception=exception,
            context=context
        )

async def log_system_error(message: str, service: str, exception: Exception = None, context: Dict[str, Any] = None):
    """Log a system error"""
    error_service = get_error_service()
    if error_service:
        await error_service.report_error(
            level=ErrorLevel.CRITICAL,
            category=ErrorCategory.SYSTEM,
            message=message,
            service=service,
            exception=exception,
            context=context
        )
