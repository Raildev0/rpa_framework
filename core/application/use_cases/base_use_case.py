"""
Базовый класс для всех Use Cases
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import time

from core.domain.entities import WorkflowResult
from core.domain.interfaces import ILogger


class BaseUseCase(ABC):
    """Абстрактный базовый класс для Use Cases"""

    def __init__(self, logger: ILogger):
        self.logger = logger
        self.module_name = self.__class__.__name__

    def execute(self, *args, **kwargs) -> WorkflowResult:
        """Выполнение use case с обработкой ошибок и логированием"""
        start_time = time.time()

        try:
            self.logger.info(f"Начало выполнения {self.module_name}", self.module_name)

            # Выполнение основного кода
            result = self._execute(*args, **kwargs)

            execution_time = time.time() - start_time

            self.logger.info(
                f"Успешное завершение {self.module_name}. Время выполнения: {execution_time:.2f} сек",
                self.module_name,
                {"execution_time": execution_time}
            )

            return WorkflowResult(
                success=True,
                message=f"{self.module_name} выполнен успешно",
                data=result,
                execution_time=execution_time
            )

        except Exception as e:
            execution_time = time.time() - start_time

            self.logger.error(
                f"Ошибка в {self.module_name}: {str(e)}",
                self.module_name,
                {"error": str(e), "execution_time": execution_time}
            )

            return WorkflowResult(
                success=False,
                message=f"Ошибка в {self.module_name}",
                error_details=str(e),
                execution_time=execution_time
            )

    @abstractmethod
    def _execute(self, *args, **kwargs) -> Dict[str, Any]:
        """Основная логика use case (реализуется в дочерних классах)"""
        pass