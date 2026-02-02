"""
Сервис оркестрации выполнения процессов
"""

from typing import List, Dict, Any, Optional
from core.domain.interfaces import ILogger, IProcessManager


class OrchestrationService:
    """Сервис для управления оркестрацией процессов"""

    def __init__(self, logger: ILogger, process_manager: IProcessManager):
        self.logger = logger
        self.process_manager = process_manager
        self.module_name = self.__class__.__name__

    def prepare_environment(self, applications_to_close: List[str]) -> Dict[str, bool]:
        """
        Подготовка окружения: закрытие указанных приложений

        Args:
            applications_to_close: Список имен процессов для закрытия

        Returns:
            Словарь с результатами закрытия каждого приложения
        """
        self.logger.info(
            f"Подготовка окружения. Приложения для закрытия: {applications_to_close}",
            self.module_name
        )

        if not applications_to_close:
            self.logger.info("Нет приложений для закрытия", self.module_name)
            return {}

        results = self.process_manager.close_applications(applications_to_close)

        # Логируем результаты
        for app, success in results.items():
            if success:
                self.logger.info(f"Приложение {app} успешно закрыто", self.module_name)
            else:
                self.logger.warning(f"Не удалось закрыть приложение {app}", self.module_name)

        return results

    def cleanup_environment(self, applications_to_close: List[str]) -> Dict[str, bool]:
        """
        Очистка окружения после выполнения (закрытие приложений)

        Args:
            applications_to_close: Список имен процессов для закрытия

        Returns:
            Словарь с результатами закрытия каждого приложения
        """
        self.logger.info("Очистка окружения", self.module_name)

        # Используем ту же логику, что и для подготовки
        return self.prepare_environment(applications_to_close)