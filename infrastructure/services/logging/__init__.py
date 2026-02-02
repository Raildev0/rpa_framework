"""
Фабрика для создания логгеров
"""

from typing import Dict, Any
from .rpa_logger import RPALogger
from .file_logger import FileLogger
from .console_logger import ConsoleLogger
from .unified_logger import UnifiedLogger
from .silent_logger import SilentLogger


class LoggerFactory:
    """Фабрика для создания логгеров"""

    @staticmethod
    def create_logger(config: Dict[str, Any] = None) -> ILogger:
        """
        Создание логгера на основе конфигурации

        Args:
            config: Конфигурация логирования или None для silent логгера

        Returns:
            ILogger: Созданный логгер
        """
        # Если конфигурация не передана, возвращаем silent логгер
        if config is None:
            return SilentLogger()

        logger_type = config.get('type', 'rpa')

        if logger_type == 'rpa':
            return RPALogger(config)
        elif logger_type == 'file':
            return FileLogger(config)
        elif logger_type == 'console':
            return ConsoleLogger(config)
        elif logger_type == 'unified':
            return UnifiedLogger(config)
        else:
            # По умолчанию - RPA логгер
            return RPALogger(config)