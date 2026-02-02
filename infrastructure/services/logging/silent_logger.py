"""
Тихий логгер для начальной загрузки конфигурации
"""

from typing import Optional, Dict, Any, List

from core.domain.interfaces import ILogger
from core.domain.entities import LogEntry, LogLevel


class SilentLogger(ILogger):
    """Логгер, который ничего не выводит (используется для начальной загрузки)"""

    def __init__(self):
        self._log_storage: List[LogEntry] = []
        self.module_name = "SilentLogger"

    def debug(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass  # Ничего не делаем

    def info(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass  # Ничего не делаем

    def warning(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass  # Ничего не делаем

    def error(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass  # Ничего не делаем

    def critical(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass  # Ничего не делаем

    def get_logs(self, level: Optional[str] = None, limit: int = 100) -> List[LogEntry]:
        return []