"""
Логгер в файл
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

from core.domain.interfaces import ILogger
from core.domain.entities import LogEntry, LogLevel
from core.config.settings import Settings


class FileLogger(ILogger):
    """Логгер, который пишет логи в файл"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = self._setup_logger()
        self.module_name = self.__class__.__name__

        # Хранилище логов в памяти (для тестирования и отладки)
        self._log_storage: List[LogEntry] = []
        self._max_storage_size = 1000

    def _setup_logger(self) -> logging.Logger:
        """Настройка логгера"""
        # Создание директории для логов
        log_path = Path(self.config.get('log_file_path', Settings.LOGS_DIR / 'rpa.log'))
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # Создание логгера
        logger_name = f"rpa_file_logger_{id(self)}"
        logger = logging.getLogger(logger_name)
        logger.setLevel(self._get_log_level(self.config.get('level', 'INFO')))

        # Проверяем, нет ли уже обработчиков (чтобы избежать дублирования)
        if not logger.handlers:
            # Обработчик для ротации логов
            file_handler = logging.handlers.RotatingFileHandler(
                filename=log_path,
                maxBytes=self.config.get('max_file_size_mb', 10) * 1024 * 1024,  # MB to bytes
                backupCount=self.config.get('backup_count', 5),
                encoding='utf-8'
            )

            # Форматтер
            formatter = logging.Formatter(
                fmt=self.config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)

            # Добавление обработчика
            logger.addHandler(file_handler)

        # Отключаем передачу логов родительским логгерам
        logger.propagate = False

        return logger

    def _get_log_level(self, level_str: str) -> int:
        """Конвертация строкового уровня в logging level"""
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        return level_map.get(level_str.upper(), logging.INFO)

    def _store_log(self, level: LogLevel, message: str, module: str, details: Optional[Dict] = None):
        """Сохранение лога в хранилище"""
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
        self._store_log(LogLevel.DEBUG, message, module, details)
        self.logger.debug(f"[{module}] {message}", extra=details or {})

    def info(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.INFO, message, module, details)
        self.logger.info(f"[{module}] {message}", extra=details or {})

    def warning(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.WARNING, message, module, details)
        self.logger.warning(f"[{module}] {message}", extra=details or {})

    def error(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.ERROR, message, module, details)
        self.logger.error(f"[{module}] {message}", extra=details or {})

    def critical(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.CRITICAL, message, module, details)
        self.logger.critical(f"[{module}] {message}", extra=details or {})

    def get_logs(self, level: Optional[str] = None, limit: int = 100) -> List[LogEntry]:
        """Получение логов из хранилища"""
        logs = self._log_storage

        if level:
            logs = [log for log in logs if log.level.value == level.upper()]

        return logs[-limit:] if limit > 0 else logs