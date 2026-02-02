"""
Value Objects (неизменяемые объекты)
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class EmailAddress:
    """Value Object для email адреса"""
    value: str

    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid email address: {self.value}")

    def is_valid(self) -> bool:
        """Проверка валидности email"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, self.value))

    def get_domain(self) -> str:
        """Получение домена email"""
        return self.value.split('@')[1]


@dataclass(frozen=True)
class FilePath:
    """Value Object для пути к файлу"""
    path: str

    def __post_init__(self):
        if not self.path:
            raise ValueError("File path cannot be empty")


@dataclass(frozen=True)
class ExecutionTime:
    """Value Object для времени выполнения"""
    seconds: float

    def __post_init__(self):
        if self.seconds < 0:
            raise ValueError("Execution time cannot be negative")

    def format(self) -> str:
        """Форматирование времени"""
        if self.seconds < 60:
            return f"{self.seconds:.2f} секунд"
        elif self.seconds < 3600:
            minutes = self.seconds / 60
            return f"{minutes:.2f} минут"
        else:
            hours = self.seconds / 3600
            return f"{hours:.2f} часов"