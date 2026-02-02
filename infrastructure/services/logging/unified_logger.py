"""
Унифицированный логгер с поддержкой вывода в файл и консоль и сессионными файлами
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

from core.domain.interfaces import ILogger
from core.domain.entities import LogEntry, LogLevel
from core.config.settings import Settings


class UnifiedLogger(ILogger):
    """Унифицированный логгер с поддержкой вывода в файл и консоль"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.start_time = datetime.now()
        self._log_storage: List[LogEntry] = []
        self._max_storage_size = 1000
        self.module_name = self.__class__.__name__

        # Создаем структуру директорий
        self._ensure_directories()

        # Инициализируем логгер
        self.logger = self._setup_logger()

        # Записываем заголовок сессии
        self._write_session_header()

    def _ensure_directories(self):
        """Создание необходимых директорий"""
        # Определяем базовую директорию
        log_path = Path(self.config.get('log_file_path', './var/logs/rpa.log'))
        logs_dir = log_path.parent

        # Основная директория для логов
        logs_dir.mkdir(parents=True, exist_ok=True)

        # Директория для сессионных логов (текущие логи)
        self.session_logs_dir = logs_dir / 'sessions'
        self.session_logs_dir.mkdir(parents=True, exist_ok=True)

    def _generate_log_filename(self) -> str:
        """Генерация имени файла лога в формате Log_дд-мм-гггг_чч-мм-сс.txt"""
        timestamp = self.start_time.strftime("%d-%m-%Y_%H-%M-%S")
        return f"Log_{timestamp}.txt"

    def _get_session_log_path(self) -> Path:
        """Получение пути к файлу лога текущей сессии"""
        filename = self._generate_log_filename()
        return self.session_logs_dir / filename

    def _setup_logger(self) -> logging.Logger:
        """Настройка унифицированного логгера"""
        # Создаем логгер
        timestamp_str = self.start_time.strftime("%Y%m%d_%H%M%S_%f")
        logger_name = f"rpa_logger_{timestamp_str}"
        logger = logging.getLogger(logger_name)

        # Устанавливаем уровень логирования
        logger.setLevel(self._get_log_level(self.config.get('level', 'INFO')))

        # Очищаем старые обработчики (если есть)
        logger.handlers.clear()

        # Создаем КАСТОМНЫЙ форматтер (правильный формат)
        class RPALogFormatter(logging.Formatter):
            def format(self, record):
                # Получаем время в нужном формате
                log_time = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")

                # Получаем модуль из rpa_module
                module = getattr(record, 'rpa_module', '')

                # Форматируем сообщение
                if module:
                    return f"[{record.levelname}][{log_time}][{module}]: {record.getMessage()}"
                else:
                    return f"[{record.levelname}][{log_time}]: {record.getMessage()}"

        formatter = RPALogFormatter()

        # Файловый обработчик для сессионного лога
        if self.config.get('file_output', True):
            session_log_path = self._get_session_log_path()

            file_handler = logging.handlers.RotatingFileHandler(
                filename=session_log_path,
                maxBytes=self.config.get('max_file_size_mb', 10) * 1024 * 1024,
                backupCount=self.config.get('backup_count', 5),
                encoding='utf-8'
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        # Консольный обработчик
        if self.config.get('console_output', True):
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # Отключаем передачу логов родительским логгерам
        logger.propagate = False

        return logger

    def _write_session_header(self):
        """Запись заголовка сессии в лог файл"""
        header_lines = [
            "=" * 80,
            f"RPA Framework Session Log (UnifiedLogger)",
            f"Session Started: {self.start_time.strftime('%d-%m-%Y %H:%M:%S')}",
            f"Log File: {self._get_session_log_path()}",
            f"Log Level: {self.config.get('level', 'INFO')}",
            "=" * 80,
            ""
        ]

        # Пишем заголовок через логгер INFO
        for line in header_lines:
            self.logger.info(line, extra={'rpa_module': 'RPA_Logger'})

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
        extra = {'rpa_module': module}
        if details:
            for key, value in details.items():
                extra[f'detail_{key}'] = str(value)
        self.logger.debug(message, extra=extra)

    def info(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.INFO, message, module, details)
        extra = {'rpa_module': module}
        if details:
            for key, value in details.items():
                extra[f'detail_{key}'] = str(value)
        self.logger.info(message, extra=extra)

    def warning(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.WARNING, message, module, details)
        extra = {'rpa_module': module}
        if details:
            for key, value in details.items():
                extra[f'detail_{key}'] = str(value)
        self.logger.warning(message, extra=extra)

    def error(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.ERROR, message, module, details)
        extra = {'rpa_module': module}
        if details:
            for key, value in details.items():
                extra[f'detail_{key}'] = str(value)
        self.logger.error(message, extra=extra)

    def critical(self, message: str, module: str = "", details: Optional[Dict] = None):
        self._store_log(LogLevel.CRITICAL, message, module, details)
        extra = {'rpa_module': module}
        if details:
            for key, value in details.items():
                extra[f'detail_{key}'] = str(value)
        self.logger.critical(message, extra=extra)

    def get_logs(self, level: Optional[str] = None, limit: int = 100) -> List[LogEntry]:
        """Получение логов из хранилища"""
        logs = self._log_storage

        if level:
            logs = [log for log in logs if log.level.value == level.upper()]

        return logs[-limit:] if limit > 0 else logs

    def get_session_log_path(self) -> Path:
        """Получение пути к файлу лога текущей сессии"""
        return self._get_session_log_path()

    def get_session_info(self) -> Dict[str, Any]:
        """Получение информации о текущей сессии"""
        return {
            'start_time': self.start_time,
            'log_file': str(self._get_session_log_path()),
            'log_level': self.config.get('level', 'INFO'),
            'total_logs': len(self._log_storage)
        }