"""
Сущности предметной области
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any


class LogLevel(Enum):
    """Уровни логирования"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class LogEntry:
    """Запись лога"""
    timestamp: datetime
    level: LogLevel
    message: str
    module: str
    details: Optional[Dict[str, Any]] = None


@dataclass
class Application:
    """Сущность приложения"""
    name: str
    process_name: str
    display_name: Optional[str] = None


@dataclass
class WorkflowResult:
    """Результат выполнения workflow"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error_details: Optional[str] = None
    execution_time: Optional[float] = None


@dataclass
class Configuration:
    """Конфигурация приложения"""
    app_name: str
    version: str
    debug: bool
    max_retries: int
    retry_delay: int
    log_level: str
    applications_to_close: List[str]