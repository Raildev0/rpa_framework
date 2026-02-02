# infrastructure/services/logging/logger.py
import logging
import sys
from pathlib import Path


class RPALogger:
    def __init__(self):
        self.logger = logging.getLogger('rpa_framework')
        self._setup_logging()

    def _setup_logging(self):
        """Настройка логирования в файл и консоль"""
        # Создаем папку для логов
        log_dir = Path('var/logs')
        log_dir.mkdir(parents=True, exist_ok=True)

        # Форматтер
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Файловый обработчик
        file_handler = logging.FileHandler(
            log_dir / 'rpa_gui.log',
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)

        # Консольный обработчик
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        # Применяем обработчики
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        self.logger.setLevel(logging.DEBUG)

    def info(self, message, user_action=None):
        """Логирование информационных сообщений с аудитом действий"""
        if user_action:
            message = f"[USER ACTION] {user_action}: {message}"
        self.logger.info(message)

    def error(self, message, exc_info=False):
        self.logger.error(message, exc_info=exc_info)

    def warning(self, message):
        self.logger.warning(message)

    def debug(self, message):
        self.logger.debug(message)


# Синглтон логгера
logger = RPALogger()