"""
Настройки приложения
"""

import os
from pathlib import Path
from typing import Dict, Any


class Settings:
    """Класс для хранения настроек приложения"""

    # Базовые пути
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    CONFIG_DIR = BASE_DIR / "configs"
    CREDENTIALS_DIR = CONFIG_DIR / "credentials"
    WORKFLOWS_CONFIG_DIR = CONFIG_DIR / "workflows"
    VAR_DIR = BASE_DIR / "var"
    LOGS_DIR = VAR_DIR / "logs"
    CACHE_DIR = VAR_DIR / "cache"
    TEMP_DIR = VAR_DIR / "temp"
    OUTPUTS_DIR = VAR_DIR / "outputs"

    # Файлы конфигурации
    DEFAULT_CONFIG_FILE = CONFIG_DIR / "config.yaml"
    DEFAULT_CREDENTIALS_FILE = CREDENTIALS_DIR / "default.yaml"

    @classmethod
    def ensure_directories(cls):
        """Создание необходимых директорий"""
        directories = [
            cls.CONFIG_DIR,
            cls.CREDENTIALS_DIR,
            cls.WORKFLOWS_CONFIG_DIR,
            cls.VAR_DIR,
            cls.LOGS_DIR,
            cls.CACHE_DIR,
            cls.TEMP_DIR,
            cls.OUTPUTS_DIR
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_database_url(cls, credentials: Dict[str, Any]) -> str:
        """Получение URL для подключения к БД"""
        db_config = credentials.get('database', {})

        if not db_config:
            return ""

        return (
            f"postgresql://{db_config.get('username', '')}:"
            f"{db_config.get('password', '')}@"
            f"{db_config.get('host', 'localhost')}:"
            f"{db_config.get('port', 5432)}/"
            f"{db_config.get('database_name', '')}"
        )