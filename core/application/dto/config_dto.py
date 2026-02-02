"""
Data Transfer Objects для конфигурации
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class LoggingConfigDTO:
    """DTO для настроек логирования"""
    level: str
    console_output: bool
    file_output: bool
    log_file_path: str
    max_file_size_mb: int
    backup_count: int
    format: str


@dataclass
class ProcessConfigDTO:
    """DTO для настроек процессов"""
    timeout_seconds: int
    wait_between_actions: float


@dataclass
class ApplicationConfigDTO:
    """DTO для настроек приложения"""
    app_name: str
    version: str
    debug: bool
    max_retries: int
    retry_delay: int
    applications_to_close: List[str] = field(default_factory=list)
    logging: Optional[LoggingConfigDTO] = None
    process: Optional[ProcessConfigDTO] = None
    drivers: Dict[str, str] = field(default_factory=dict)
    additional_config: Dict[str, Any] = field(default_factory=dict)