"""
Упрощенная точка входа для тестирования
"""

import sys
import os
from datetime import datetime

# Добавление корня проекта в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from infrastructure.services.logging import LoggerFactory


def main():
    """Простой тест логгера"""
    try:
        print("Тестирование RPA Logger...")

        # Создаем логгер
        logger_config = {
            'type': 'rpa',
            'level': 'DEBUG',
            'console_output': True,
            'file_output': True,
            'log_file_path': './var/logs/rpa.log',
            'max_file_size_mb': 10,
            'backup_count': 5
        }

        logger = LoggerFactory.create_logger(logger_config)

        # Тестируем разные уровни логирования
        logger.debug("Тестовое DEBUG сообщение", "TestModule", {"test": "value1"})
        logger.info("Тестовое INFO сообщение", "TestModule", {"test": "value2"})
        logger.warning("Тестовое WARNING сообщение", "TestModule", {"test": "value3"})
        logger.error("Тестовое ERROR сообщение", "TestModule", {"test": "value4"})
        logger.critical("Тестовое CRITICAL сообщение", "TestModule", {"test": "value5"})

        # Тестируем без модуля
        logger.info("Сообщение без модуля")

        # Получаем информацию о сессии
        if hasattr(logger, 'get_session_info'):
            session_info = logger.get_session_info()
            print(f"\nИнформация о сессии:")
            print(f"  Время начала: {session_info['start_time']}")
            print(f"  Файл лога: {session_info['log_file']}")
            print(f"  Уровень логирования: {session_info['log_level']}")
            print(f"  Всего записей: {session_info['total_logs']}")

        print("\nТестирование завершено успешно!")
        return 0

    except Exception as e:
        print(f"\nОшибка при тестировании: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())