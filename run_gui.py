#!/usr/bin/env python3
"""
Основной файл запуска RPA Framework GUI
"""

import sys
import os
from pathlib import Path


def setup_environment():
    """Настройка окружения"""
    print("=" * 60)
    print("🚀 RPA Framework GUI v1.0.0")
    print("=" * 60)

    # Путь к плагинам Qt для Windows
    plugin_path = r'W:\Рабочее пространство\pattern\rpa_framework\venv\Lib\site-packages\PyQt5\qt5\plugins'
    if os.path.exists(plugin_path):
        os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = plugin_path
        print(f"✅ Путь к плагинам Qt: {plugin_path}")
    else:
        # Пробуем найти альтернативные пути
        alt_paths = [
            os.path.join(os.path.dirname(sys.executable), 'Lib', 'site-packages', 'PyQt5', 'qt5', 'plugins'),
            os.path.join(os.path.dirname(sys.executable), 'Lib', 'site-packages', 'PyQt5', 'Qt5', 'plugins'),
            os.path.join(os.path.dirname(sys.executable), 'Lib', 'site-packages', 'PyQt5', 'Qt', 'plugins'),
        ]
        for alt_path in alt_paths:
            if os.path.exists(alt_path):
                os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = alt_path
                print(f"✅ Найден альтернативный путь: {alt_path}")
                break
        else:
            print("⚠️  Путь к плагинам Qt не найден")

    os.environ['QT_DEBUG_PLUGINS'] = '0'

    # Добавляем путь к проекту
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))

    print(f"📁 Рабочая директория: {os.getcwd()}")
    print(f"🐍 Python: {sys.version.split()[0]}")
    print("=" * 60)


def check_dependencies():
    """Проверка зависимостей"""
    print("🔍 Проверка зависимостей...")

    dependencies = {
        'PyQt5': ('pip install PyQt5', True),
        'psutil': ('pip install psutil', False),
        'PyYAML': ('pip install PyYAML', False),
        'schedule': ('pip install schedule', False),
    }

    missing_required = []
    missing_optional = []

    for dep, (install_cmd, required) in dependencies.items():
        try:
            __import__(dep)
            print(f"✅ {dep}")
        except ImportError:
            if required:
                print(f"❌ {dep} (ОБЯЗАТЕЛЬНО)")
                missing_required.append((dep, install_cmd))
            else:
                print(f"⚠️  {dep} (необязательно)")
                missing_optional.append((dep, install_cmd))

    return missing_required, missing_optional


def install_missing_dependencies(missing_deps):
    """Установка отсутствующих зависимостей"""
    if not missing_deps:
        return True

    print(f"\n⚠️  Отсутствуют {len(missing_deps)} зависимостей:")
    for dep, cmd in missing_deps:
        print(f"   {dep}: {cmd}")

    response = input("\nУстановить автоматически? (y/n): ")
    if response.lower() == 'y':
        import subprocess
        for dep, cmd in missing_deps:
            print(f"Установка {dep}...")
            try:
                # Извлекаем имя пакета из команды
                package_name = dep
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package_name])
                print(f"   ✅ {dep} установлен")
            except subprocess.CalledProcessError as e:
                print(f"   ❌ Ошибка установки {dep}: {e}")
                return False
        return True
    return False


def launch_gui():
    """Запуск GUI"""
    print("\n🚀 Запуск GUI...")

    try:
        from PyQt5.QtWidgets import QApplication

        # Создаем приложение
        app = QApplication(sys.argv)
        app.setApplicationName("RPA Framework")
        app.setOrganizationName("RPA Team")

        print("✅ Приложение Qt создано")

        # Загружаем основной GUI
        from presentation.gui_app import main as gui_main
        print("✅ GUI загружен")

        return gui_main()

    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
        print("\nПроверьте структуру проекта:")
        print("  presentation/gui_app.py должен существовать")
        return 1
    except Exception as e:
        print(f"❌ Ошибка запуска GUI: {e}")
        import traceback
        traceback.print_exc()
        return 1


def main():
    """Главная функция"""
    # Настраиваем окружение
    setup_environment()

    # Проверяем зависимости
    missing_required, missing_optional = check_dependencies()

    # Если нет обязательных зависимостей - выходим
    if missing_required:
        if not install_missing_dependencies(missing_required):
            print("\n❌ Не удалось установить обязательные зависимости")
            print("Установите вручную:")
            for dep, cmd in missing_required:
                print(f"  {cmd}")
            input("\nНажмите Enter для выхода...")
            return 1

    # Опциональные зависимости
    if missing_optional:
        response = input(f"\nУстановить {len(missing_optional)} необязательных зависимостей? (y/n): ")
        if response.lower() == 'y':
            install_missing_dependencies(missing_optional)

    # Запускаем GUI
    result = launch_gui()

    if result != 0:
        print(f"\n⚠️  GUI завершился с кодом {result}")

    return result


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n👋 Прервано пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Непредвиденная ошибка: {e}")
        import traceback

        traceback.print_exc()
        input("\nНажмите Enter для выхода...")
        sys.exit(1)