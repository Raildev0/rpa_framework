"""
Композитный логгер (и в файл, и в консоль)
"""

from typing import Optional, Dict, Any, List

from core.domain.interfaces import ILogger
from core.domain.entities import LogEntry
from .file_logger import FileLogger
from .console_logger import ConsoleLogger


class CompositeLogger(ILogger):
    """Композитный логгер, который пишет и в файл, и в консоль"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.module_name = self.__class__.__name__

        # Определяем, какие логгеры нужно создавать
        self.use_file_logger = config.get('file_output', True)
        self.use_console_logger = config.get('console_output', True)

        # Создаем логгеры только если они нужны
        if self.use_file_logger:
            file_config = config.copy()
            file_config['type'] = 'file'
            self.file_logger = FileLogger(file_config)
        else:
            self.file_logger = None

        if self.use_console_logger:
            console_config = config.copy()
            console_config['type'] = 'console'
            self.console_logger = ConsoleLogger(console_config)
        else:
            self.console_logger = None

        # Собственное хранилище для композитного логгера
        self._log_storage: List[LogEntry] = []
        self._max_storage_size = 1000

    def _store_log(self, level: LogEntry, message: str, module: str, details: Optional[Dict] = None):
        """Сохранение лога в хранилище композитного логгера"""
        from datetime import datetime
        from core.domain.entities import LogLevel

        log_entry = LogEntry(
            timestamp=datetime.now(),
            level=level,
            message=message,
            module=module,
            details=details
        )

        self._log_storage.append(log_entry)

        # Ограничение размера хранилища
        if len(self._log_storage) > self._max_storage_size:
            self._log_storage = self._log_storage[-self._max_storage_size:]

    def debug(self, message: str, module: str = "", details: Optional[Dict] = None):
        from core.domain.entities import LogLevel
        self._store_log(LogLevel.DEBUG, message, module, details)
        if self.file_logger:
            self.file_logger.debug(message, module, details)
        if self.console_logger:
            self.console_logger.debug(message, module, details)

    def info(self, message: str, module: str = "", details: Optional[Dict] = None):
        from core.domain.entities import LogLevel
        self._store_log(LogLevel.INFO, message, module, details)
        if self.file_logger:
            self.file_logger.info(message, module, details)
        if self.console_logger:
            self.console_logger.info(message, module, details)

    def warning(self, message: str, module: str = "", details: Optional[Dict] = None):
        from core.domain.entities import LogLevel
        self._store_log(LogLevel.WARNING, message, module, details)
        if self.file_logger:
            self.file_logger.warning(message, module, details)
        if self.console_logger:
            self.console_logger.warning(message, module, details)

    def error(self, message: str, module: str = "", details: Optional[Dict] = None):
        from core.domain.entities import LogLevel
        self._store_log(LogLevel.ERROR, message, module, details)
        if self.file_logger:
            self.file_logger.error(message, module, details)
        if self.console_logger:
            self.console_logger.error(message, module, details)

    def critical(self, message: str, module: str = "", details: Optional[Dict] = None):
        from core.domain.entities import LogLevel
        self._store_log(LogLevel.CRITICAL, message, module, details)
        if self.file_logger:
            self.file_logger.critical(message, module, details)
        if self.console_logger:
            self.console_logger.critical(message, module, details)

    def get_logs(self, level: Optional[str] = None, limit: int = 100) -> List[LogEntry]:
        """Получение логов из хранилища композитного логгера"""
        logs = self._log_storage

        if level:
            logs = [log for log in logs if log.level.value == level.upper()]

        return logs[-limit:] if limit > 0 else logs