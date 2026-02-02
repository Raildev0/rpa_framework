#!/usr/bin/env python3
"""
Диагностика Qt на Windows
"""

import os
import sys
import subprocess
import site


def get_qt_plugin_paths():
    """Поиск путей к плагинам Qt на Windows"""
    paths = []

    # 1. Проверяем стандартные пути PyQt5
    try:
        import PyQt5
        pyqt_path = os.path.dirname(PyQt5.__file__)

        # Вариант 1: PyQt5/Qt/plugins
        path1 = os.path.join(pyqt_path, 'Qt', 'plugins')
        if os.path.exists(path1):
            paths.append(path1)
            print(f"✓ Найден путь PyQt5/Qt/plugins: {path1}")

        # Вариант 2: PyQt5/Qt5/plugins
        path2 = os.path.join(pyqt_path, 'Qt5', 'plugins')
        if os.path.exists(path2):
            paths.append(path2)
            print(f"✓ Найден путь PyQt5/Qt5/plugins: {path2}")

        # Вариант 3: PyQt5/qt5/plugins
        path3 = os.path.join(pyqt_path, 'qt5', 'plugins')
        if os.path.exists(path3):
            paths.append(path3)
            print(f"✓ Найден путь PyQt5/qt5/plugins: {path3}")

    except ImportError:
        print("✗ PyQt5 не установлен")

    # 2. Проверяем пути site-packages
    for site_dir in site.getsitepackages():
        # PyQt5 в site-packages
        pyqt_site_path = os.path.join(site_dir, 'PyQt5')
        if os.path.exists(pyqt_site_path):
            # Проверяем различные варианты
            variants = ['Qt/plugins', 'Qt5/plugins', 'qt5/plugins', 'plugins']
            for variant in variants:
                test_path = os.path.join(pyqt_site_path, variant)
                if os.path.exists(test_path):
                    paths.append(test_path)
                    print(f"✓ Найден путь в site-packages: {test_path}")

    # 3. Проверяем системные пути
    system_paths = [
        r'C:\Python39\Lib\site-packages\PyQt5\Qt5\plugins',
        r'C:\Python310\Lib\site-packages\PyQt5\Qt5\plugins',
        r'C:\Python311\Lib\site-packages\PyQt5\Qt5\plugins',
        r'C:\Program Files\Python39\Lib\site-packages\PyQt5\Qt5\plugins',
        r'C:\Program Files\Python310\Lib\site-packages\PyQt5\Qt5\plugins',
        r'C:\Program Files\Python311\Lib\site-packages\PyQt5\Qt5\plugins',
    ]

    for sys_path in system_paths:
        if os.path.exists(sys_path):
            paths.append(sys_path)
            print(f"✓ Найден системный путь: {sys_path}")

    return paths


def fix_qt_environment():
    """Исправление окружения Qt"""
    print("\n" + "=" * 60)
    print("Исправление окружения Qt")
    print("=" * 60)

    # Получаем все возможные пути
    plugin_paths = get_qt_plugin_paths()

    if not plugin_paths:
        print("\n✗ Не найдены пути к плагинам Qt!")
        print("Попробуйте переустановить PyQt5:")
        print("pip uninstall PyQt5 PyQt5-sip PyQt5-stubs -y")
        print("pip install PyQt5==5.15.9")
        return False

    # Пробуем каждый путь
    for i, plugin_path in enumerate(plugin_paths):
        print(f"\nПопытка {i + 1}: Устанавливаем путь {plugin_path}")

        # Устанавливаем переменные окружения
        os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = plugin_path
        os.environ['QT_DEBUG_PLUGINS'] = '1'

        # Пробуем импортировать Qt
        try:
            # Перезагружаем sys.modules чтобы сбросить кэш
            if 'PyQt5' in sys.modules:
                del sys.modules['PyQt5']
                del sys.modules['PyQt5.QtCore']
                del sys.modules['PyQt5.QtWidgets']

            from PyQt5.QtWidgets import QApplication
            from PyQt5.QtCore import QLibraryInfo

            # Создаем простое приложение
            app = QApplication([])

            print(f"✓ УСПЕХ! Путь работает: {plugin_path}")
            print(f"✓ Qt version: {QLibraryInfo.version().toString()}")

            # Сохраняем рабочий путь в файл
            with open('qt_fix.txt', 'w') as f:
                f.write(f"QT_QPA_PLATFORM_PLUGIN_PATH={plugin_path}")

            print(f"\n✓ Настройки сохранены в qt_fix.txt")
            print("✓ Добавьте в run_gui.py перед импортом PyQt5:")
            print(f'  os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = "{plugin_path}"')

            app.quit()
            return True

        except Exception as e:
            print(f"✗ Ошибка: {e}")
            continue

    print("\n✗ Все пути не сработали!")
    return False


def reinstall_qt_with_wheel():
    """Переустановка Qt с правильным wheel"""
    print("\n" + "=" * 60)
    print("Переустановка PyQt5 с правильным wheel")
    print("=" * 60)

    # Определяем разрядность Python
    is_64bit = sys.maxsize > 2 ** 32
    arch = "64-bit" if is_64bit else "32-bit"
    print(f"Python architecture: {arch}")

    # Определяем версию Python
    python_version = f"{sys.version_info.major}{sys.version_info.minor}"
    print(f"Python version: {python_version}")

    # Удаляем старые пакеты
    print("\nУдаляем старые пакеты...")
    subprocess.call([sys.executable, "-m", "pip", "uninstall", "-y",
                     "PyQt5", "PyQt5-sip", "PyQt5-stubs", "PyQtChart"])

    # Устанавливаем правильный wheel
    print("\nУстанавливаем PyQt5 с официального сайта...")

    # Для Windows обычно нужен этот wheel
    wheel_url = "https://files.pythonhosted.org/packages/f7/4a/71baffe6e5f5f8347b2e5c0b3b01ba6d154c14c016154646c5c7acdcc42/PyQt5-5.15.9-cp39-cp39-win_amd64.whl"

    # Меняем в зависимости от версии Python
    if python_version == "39":
        wheel_url = "https://files.pythonhosted.org/packages/f7/4a/71baffe6e5f5f8347b2e5c0b3b01ba6d154c14c016154646c5c7acdcc42/PyQt5-5.15.9-cp39-cp39-win_amd64.whl"
    elif python_version == "310":
        wheel_url = "https://files.pythonhosted.org/packages/3d/2e/2e8c6f4e22a427ef1c8fa50f85738d5b5ce5b3a8271f1ed8f96c0c8c7d2b/PyQt5-5.15.9-cp310-cp310-win_amd64.whl"
    elif python_version == "311":
        wheel_url = "https://files.pythonhosted.org/packages/3a/ff/0cbe6e71807afee7d2f7a3976e82cc25339212b5e7177c8dee6cf19c2c8f/PyQt5-5.15.9-cp311-cp311-win_amd64.whl"
    elif python_version == "312":
        wheel_url = "https://files.pythonhosted.org/packages/54/38/5a427a2fbaef0d28d734b2f3df6e0aaab3bbef169564aec13613cbb3f4ac/PyQt5-5.15.9-cp312-cp312-win_amd64.whl"

    print(f"Скачиваем wheel: {wheel_url}")

    try:
        subprocess.call([sys.executable, "-m", "pip", "install", wheel_url])
        print("✓ PyQt5 установлен")

        # Устанавливаем остальные пакеты
        subprocess.call([sys.executable, "-m", "pip", "install", "PyQt5-sip", "PyQtChart", "psutil", "PyYAML"])
        print("✓ Все зависимости установлены")

        return True

    except Exception as e:
        print(f"✗ Ошибка установки: {e}")
        return False


def main():
    """Основная функция"""
    print("=" * 60)
    print("Диагностика и исправление Qt на Windows")
    print("=" * 60)

    print("\n1. Поиск путей к плагинам Qt...")
    paths = get_qt_plugin_paths()

    if paths:
        print(f"\nНайдено {len(paths)} возможных путей")

        print("\n2. Пробуем исправить окружение...")
        if fix_qt_environment():
            print("\n✓ Проблема решена!")
            print("✓ Запустите run_gui.py снова")
            return

    print("\n3. Пробуем переустановить PyQt5...")
    response = input("\nПереустановить PyQt5? (y/n): ")
    if response.lower() == 'y':
        if reinstall_qt_with_wheel():
            print("\n✓ PyQt5 переустановлен")
            print("✓ Пробуем запустить fix_qt_environment снова...")
            fix_qt_environment()

    print("\n" + "=" * 60)
    print("РЕКОМЕНДАЦИИ:")
    print("1. Используйте Tkinter GUI (работает сейчас)")
    print("2. Или установите Anaconda и используйте conda install pyqt")
    print("3. Или используйте PySide6 вместо PyQt5")
    print("=" * 60)

    input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    main()