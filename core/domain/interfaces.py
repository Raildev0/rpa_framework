"""
Интерфейсы (абстрактные классы) для всех компонентов системы
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from datetime import datetime

from .entities import LogEntry, WorkflowResult, Application


class ILogger(ABC):
    """Интерфейс для логгера"""

    @abstractmethod
    def debug(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    @abstractmethod
    def info(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    @abstractmethod
    def warning(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    @abstractmethod
    def error(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    @abstractmethod
    def critical(self, message: str, module: str = "", details: Optional[Dict] = None):
        pass

    @abstractmethod
    def get_logs(self, level: Optional[str] = None, limit: int = 100) -> List[LogEntry]:
        pass


class IDriver(ABC):
    """Базовый интерфейс для всех драйверов"""

    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Инициализация драйвера"""
        pass

    @abstractmethod
    def close(self) -> bool:
        """Закрытие драйвера и освобождение ресурсов"""
        pass

    @abstractmethod
    def is_running(self) -> bool:
        """Проверка, запущен ли драйвер"""
        pass


class IUseCase(ABC):
    """Базовый интерфейс для Use Cases"""

    @abstractmethod
    def execute(self, *args, **kwargs) -> WorkflowResult:
        """Выполнение use case"""
        pass


class IProcessManager(ABC):
    """Интерфейс для управления процессами"""

    @abstractmethod
    def close_application(self, process_name: str) -> bool:
        """Закрытие приложения по имени процесса"""
        pass

    @abstractmethod
    def close_applications(self, process_names: List[str]) -> Dict[str, bool]:
        """Закрытие нескольких приложений"""
        pass

    @abstractmethod
    def is_application_running(self, process_name: str) -> bool:
        """Проверка, запущено ли приложение"""
        pass