#!/usr/bin/env python3
"""
Хелпер для работы с RPA Framework
"""

import sys
import os
from pathlib import Path

# Добавление корня проекта в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config.config_loader import ConfigLoader
from core.config.settings import Settings


def show_help():
    """Показать справку"""
    help_text = """
RPA Framework Helper - Управление и утилиты

Основные команды:
  python main.py [опции]          Запуск RPA Framework
  python scripts/rpa_helper.py    Эта справка

Управление логами:
  python scripts/log_manager.py --list      Список логов
  python scripts/log_manager.py --view 1    Просмотр лога
  python scripts/log_manager.py --search ERROR  Поиск ошибок
  python scripts/log_manager.py --cleanup 10    Очистка старых логов

Профили логирования:
  python main.py --list-profiles           Список профилей
  python main.py --profile development     Запуск с профилем разработки
  python main.py --profile production      Продакшен профиль
  python main.py --profile testing         Тестовый профиль
  python main.py --profile verbose         Подробные логи
  python main.py --profile silent          Только ошибки

Примеры:
  # Разработка с подробными логами
  python main.py --profile development --log-level DEBUG

  # Тестирование (только ошибки)
  python main.py --profile testing

  # Продакшен (в файл, без консоли)
  python main.py --profile production

  # Быстрый запуск
  python main.py
    """
    print(help_text)


def check_structure():
    """Проверка структуры проекта"""
    print("Проверка структуры RPA Framework...")

    required_dirs = [
        'configs',
        'configs/credentials',
        'configs/workflows',
        'core',
        'core/domain',
        'core/application',
        'core/application/use_cases',
        'core/application/dto',
        'core/application/services',
        'core/config',
        'infrastructure',
        'infrastructure/services/logging',
        'infrastructure/utils',
        'var/logs/sessions',
        'var/logs/archive',
        'var/outputs',
        'var/temp',
        'var/cache'
    ]

    missing = []
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            missing.append(dir_path)

    if missing:
        print("⚠️  Отсутствуют директории:")
        for dir_path in missing:
            print(f"  - {dir_path}")
        print("\nСоздать? (y/n): ", end='')
        if input().lower() == 'y':
            Settings.ensure_directories()
            print("✅ Директории созданы")
    else:
        print("✅ Структура проекта в порядке")


def show_config_info():
    """Показать информацию о конфигурации"""
    try:
        config_loader = ConfigLoader()
        config_file = str(Settings.DEFAULT_CONFIG_FILE)

        if not os.path.exists(config_file):
            config_file = 'configs/config.yaml'

        config = config_loader.load_config(config_file)

        print("\nИнформация о конфигурации:")
        print("=" * 60)
        print(f"Приложение: {config.app_name} v{config.version}")
        print(f"Конфиг файл: {config_file}")
        print(f"Текущий профиль: {config.additional_config.get('active_profile', 'N/A')}")
        print(f"Доступные профили: {', '.join(config.additional_config.get('available_profiles', []))}")
        print(f"Уровень логирования: {config.logging.level}")
        print(f"Лог файл: {config.logging.log_file_path}")
        print(f"Закрыть приложения: {len(config.applications_to_close)}")
        print("=" * 60)

    except Exception as e:
        print(f"Ошибка загрузки конфигурации: {str(e)}")


def main():
    """Точка входа"""
    import argparse

    parser = argparse.ArgumentParser(description='RPA Framework Helper')
    parser.add_argument('--check', action='store_true', help='Проверить структуру проекта')
    parser.add_argument('--config-info', action='store_true', help='Показать информацию о конфигурации')
    parser.add_argument('--quick-start', action='store_true', help='Быстрый старт')

    args = parser.parse_args()

    if args.check:
        check_structure()
    elif args.config_info:
        show_config_info()
    elif args.quick_start:
        print("Быстрый старт RPA Framework:")
        print("1. python main.py --list-profiles")
        print("2. python main.py --profile development")
        print("3. python scripts/log_manager.py --list")
    else:
        show_help()


if __name__ == "__main__":
    main()