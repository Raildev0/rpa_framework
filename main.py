"""
Точка входа в RPA Framework
"""

import sys
import os
from datetime import datetime

# Добавление корня проекта в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config.config_loader import ConfigLoader
from core.config.settings import Settings
from core.application.services.orchestration_service import OrchestrationService
from infrastructure.services.logging import LoggerFactory
from infrastructure.utils.process_manager import ProcessManager


def run_rpa_framework(config_path: str = None, log_profile: str = None,
                      log_level: str = None, show_profiles: bool = False):
    """Основная логика запуска RPA Framework"""

    # 1. Создание необходимых директорий
    Settings.ensure_directories()

    # 2. Загружаем конфигурацию
    config_loader = ConfigLoader()

    if config_path and os.path.exists(config_path):
        config = config_loader.load_config(config_path)
    else:
        default_config = str(Settings.DEFAULT_CONFIG_FILE)
        if os.path.exists(default_config):
            config = config_loader.load_config(default_config)
        else:
            config = config_loader.load_config('configs/config.yaml')

    # 3. Показываем доступные профили если нужно
    if show_profiles:
        profiles = config.additional_config.get('available_profiles', [])
        current = config.additional_config.get('active_profile', 'N/A')

        print(f"\n{'='*60}")
        print(f"Доступные профили логирования:")
        print(f"{'='*60}")
        for profile in profiles:
            prefix = "➤ " if profile == current else "  "
            print(f"{prefix}{profile}")

        print(f"\nТекущий профиль: {current}")
        print(f"Чтобы изменить профиль: python main.py --profile <имя>")
        print(f"{'='*60}")
        return None, None

    # 4. Переопределяем профиль если указан
    if log_profile:
        # Проверяем что профиль существует
        profiles = config.additional_config.get('available_profiles', [])
        if log_profile in profiles:
            # Обновляем активный профиль
            config.additional_config['active_profile'] = log_profile
            # Перезагружаем настройки логирования из профиля
            profiles_config = config.additional_config.get('profiles', {}).get('logging_profiles', {})
            profile_config = profiles_config.get(log_profile, {})

            # Обновляем настройки логгера
            config.logging.level = profile_config.get('level', config.logging.level)
            config.logging.console_output = profile_config.get('console_output', config.logging.console_output)
            config.logging.file_output = profile_config.get('file_output', config.logging.file_output)
            config.logging.log_file_path = profile_config.get('log_file_path', config.logging.log_file_path)
            config.logging.max_file_size_mb = profile_config.get('max_file_size_mb', config.logging.max_file_size_mb)
            config.logging.backup_count = profile_config.get('backup_count', config.logging.backup_count)
        else:
            print(f"\n⚠️  Профиль '{log_profile}' не найден!")
            print(f"Доступные профили: {', '.join(profiles)}")
            return False, f"Профиль '{log_profile}' не найден"

    # 5. Переопределяем уровень логирования если указан (приоритет над профилем)
    if log_level:
        config.logging.level = log_level.upper()

    # 6. Создаем основной логгер
    logger_config = {
        'type': config.logging.level == 'DEBUG' and 'unified' or 'rpa',
        'level': config.logging.level,
        'console_output': config.logging.console_output,
        'file_output': config.logging.file_output,
        'log_file_path': config.logging.log_file_path,
        'max_file_size_mb': config.logging.max_file_size_mb,
        'backup_count': config.logging.backup_count
    }

    # Если в профиле указан тип логгера, используем его
    if log_profile:
        profiles_config = config.additional_config.get('profiles', {}).get('logging_profiles', {})
        profile_config = profiles_config.get(log_profile, {})
        if 'type' in profile_config:
            logger_config['type'] = profile_config['type']

    logger = LoggerFactory.create_logger(logger_config)

    # 7. Создаем остальные компоненты
    process_manager = ProcessManager(logger)
    orchestration_service = OrchestrationService(logger, process_manager)

    try:
        # 8. Логируем начало работы с информацией о профиле
        current_profile = config.additional_config.get('active_profile', 'default')
        logger.info(f"Запуск {config.app_name} v{config.version} (Профиль: {current_profile})", "RPA_Main")

        # 9. Подготовка окружения
        logger.info("Подготовка рабочего окружения...", "RPA_Main")
        close_results = orchestration_service.prepare_environment(
            config.applications_to_close
        )

        success_count = sum(1 for success in close_results.values() if success)
        total_count = len(close_results)
        logger.info(
            f"Закрыто приложений: {success_count}/{total_count}",
            "RPA_Main",
            {"closed_applications": close_results}
        )

        # 10. Основная логика
        logger.info("Выполнение основной логики...", "RPA_Main")

        running_apps = process_manager.get_running_applications()
        logger.info(
            f"Найдено запущенных процессов: {len(running_apps)}",
            "RPA_Main",
            {"running_applications_count": len(running_apps)}
        )

        for i, app in enumerate(running_apps[:5]):
            logger.debug(
                f"Процесс {i+1}: {app.get('name', 'Unknown')} (PID: {app.get('pid', 'N/A')})",
                "RPA_Main"
            )

        # 11. Очистка окружения
        logger.info("Очистка рабочего окружения...", "RPA_Main")
        close_results = orchestration_service.cleanup_environment(
            config.applications_to_close
        )

        success_count = sum(1 for success in close_results.values() if success)
        total_count = len(close_results)
        logger.info(
            f"Закрыто приложений: {success_count}/{total_count}",
            "RPA_Main",
            {"closed_applications": close_results}
        )

        # 12. Статистика через логгер
        if hasattr(logger, 'get_session_info'):
            session_info = logger.get_session_info()
            logger.info("=" * 60, "RPA_Summary")
            logger.info("RPA Framework завершил работу успешно!", "RPA_Summary")
            logger.info(f"Профиль: {current_profile}", "RPA_Summary")
            logger.info(f"Лог файл: {session_info['log_file']}", "RPA_Summary")
            logger.info("=" * 60, "RPA_Summary")

        if hasattr(logger, 'get_log_statistics'):
            stats = logger.get_log_statistics()
            logger.info("Статистика логов:", "RPA_Summary")
            logger.info(f"  Текущая сессия: {stats['current_session']['log_file']}", "RPA_Summary")
            logger.info(f"  Всего записей в памяти: {stats['current_session']['total_logs']}", "RPA_Summary")
            logger.info(f"  Файлов в sessions: {stats['sessions']['count']}", "RPA_Summary")
            logger.info(f"  Файлов в archive: {stats['archive']['count']}", "RPA_Summary")

        # 13. Финальное сообщение
        logger.info("RPA Framework завершил работу успешно", "RPA_Main")

        return True, None

    except Exception as e:
        logger.critical(f"Критическая ошибка в RPA Framework: {str(e)}", "RPA_Main")
        return False, str(e)


def main():
    """Точка входа"""
    import argparse

    parser = argparse.ArgumentParser(
        description='RPA Framework - Swiss Army Knife for Automation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  %(prog)s                          # Запуск с профилем по умолчанию
  %(prog)s --profile development    # Запуск с профилем разработки
  %(prog)s --profile production     # Запуск с продакшен профилем
  %(prog)s --profile testing        # Только ошибки, в файл
  %(prog)s --profile verbose        # Подробные логи
  %(prog)s --profile silent         # Только критические ошибки
  %(prog)s --list-profiles          # Показать доступные профили
  %(prog)s --log-level DEBUG        # Переопределить уровень
  %(prog)s --help                   # Эта справка
        """
    )

    parser.add_argument('--config', '-c', help='Путь к файлу конфигурации')
    parser.add_argument('--version', '-v', action='store_true', help='Версия приложения')
    parser.add_argument('--profile', '-p', help='Профиль логирования (development, production, testing, silent, verbose)')
    parser.add_argument('--list-profiles', '-lp', action='store_true', help='Показать доступные профили')
    parser.add_argument('--log-level', '-l', help='Уровень логирования (DEBUG, INFO, WARNING, ERROR, CRITICAL)')

    args = parser.parse_args()

    if args.version:
        print("RPA Framework v1.0.0")
        return 0

    try:
        success, error = run_rpa_framework(
            config_path=args.config,
            log_profile=args.profile,
            log_level=args.log_level,
            show_profiles=args.list_profiles
        )

        if success is None:  # Показали профили
            return 0

        if success:
            return 0
        else:
            if error:
                print(f"\nОшибка при запуске RPA Framework: {error}")
            return 1

    except Exception as e:
        print(f"\nКритическая ошибка при запуске RPA Framework: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())