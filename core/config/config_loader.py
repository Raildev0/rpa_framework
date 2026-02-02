"""
Загрузчик конфигурации из YAML файлов
"""

import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path

from core.domain.interfaces import ILogger
from core.application.dto.config_dto import ApplicationConfigDTO, LoggingConfigDTO, ProcessConfigDTO


class SilentLogger(ILogger):
    """Тихий логгер для начальной загрузки"""

    def debug(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    def info(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    def warning(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    def error(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    def critical(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    def get_logs(self, level: Optional[str] = None, limit: int = 100):
        return []


class ConfigLoader:
    """Класс для загрузки и управления конфигурацией"""

    def __init__(self, logger: Optional[ILogger] = None, base_path: Optional[str] = None):
        self.logger = logger or SilentLogger()  # Всегда есть логгер, хотя бы silent
        self.base_path = base_path or os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        self.module_name = self.__class__.__name__

    def load_config(self, config_path: str) -> ApplicationConfigDTO:
        """
        Загрузка конфигурации из YAML файла

        Args:
            config_path: Путь к файлу конфигурации

        Returns:
            ApplicationConfigDTO: Объект конфигурации
        """
        try:
            full_path = os.path.join(self.base_path, config_path)

            # Используем логгер (будет silent если не передан)
            self.logger.info(f"Загрузка конфигурации из {full_path}", self.module_name)

            if not os.path.exists(full_path):
                raise FileNotFoundError(f"Config file not found: {full_path}")

            with open(full_path, 'r', encoding='utf-8') as file:
                config_data = yaml.safe_load(file)

            # Преобразование в DTO
            config_dto = self._parse_config(config_data)

            self.logger.info(f"Конфигурация успешно загружена", self.module_name)

            return config_dto

        except Exception as e:
            error_msg = f"Ошибка загрузки конфигурации: {str(e)}"
            self.logger.error(error_msg, self.module_name)
            raise

    def _parse_config(self, config_data: Dict[str, Any]) -> ApplicationConfigDTO:
        """Парсинг данных конфигурации в DTO"""

        # Получаем активный профиль
        active_profile = config_data.get('active_logging_profile', 'development')
        profiles = config_data.get('profiles', {}).get('logging_profiles', {})

        # Выбираем настройки логирования из профиля
        logging_data = profiles.get(active_profile, {})
        if not logging_data:
            # Если профиль не найден, используем дефолтные настройки
            logging_data = config_data.get('logging', {})

        # Основные настройки
        general = config_data.get('general', {})
        process_data = config_data.get('process', {})

        # Создание DTO для логирования
        logging_config = LoggingConfigDTO(
            level=logging_data.get('level', 'INFO'),
            console_output=logging_data.get('console_output', True),
            file_output=logging_data.get('file_output', True),
            log_file_path=logging_data.get('log_file_path', './var/logs/rpa.log'),
            max_file_size_mb=logging_data.get('max_file_size_mb', 10),
            backup_count=logging_data.get('backup_count', 5),
            format=logging_data.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )

        # Создание DTO для процессов
        process_config = ProcessConfigDTO(
            timeout_seconds=process_data.get('timeout_seconds', 300),
            wait_between_actions=process_data.get('wait_between_actions', 1.0)
        )

        # Создание основного DTO
        config_dto = ApplicationConfigDTO(
            app_name=general.get('app_name', 'RPA Framework'),
            version=general.get('version', '1.0.0'),
            debug=general.get('debug', False),
            max_retries=general.get('max_retries', 3),
            retry_delay=general.get('retry_delay', 5),
            applications_to_close=config_data.get('applications_to_close', []),
            logging=logging_config,
            process=process_config,
            drivers=config_data.get('drivers', {}),
            additional_config={
                'active_profile': active_profile,
                'available_profiles': list(profiles.keys()),
                **config_data  # Все остальные данные
            }
        )

        return config_dto