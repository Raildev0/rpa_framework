#!/usr/bin/env python3
"""
Финальная рабочая версия RPA Framework GUI
"""

import sys
import os
from pathlib import Path

# Устанавливаем путь к плагинам Qt
os.environ[
    'QT_QPA_PLATFORM_PLUGIN_PATH'] = r'W:\Рабочее пространство\pattern\rpa_framework\venv\Lib\site-packages\PyQt5\qt5\plugins'
os.environ['QT_DEBUG_PLUGINS'] = '0'

# Добавляем путь к проекту
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("🚀 Запуск RPA Framework GUI")
print("=" * 60)
print(f"Python: {sys.version.split()[0]}")
print(f"Рабочая директория: {os.getcwd()}")
print("=" * 60)

try:
    from PyQt5.QtWidgets import QApplication

    # from PyQt5.QtCore import Qt  # Закомментировали импорт Qt

    # Настраиваем приложение
    app = QApplication(sys.argv)
    app.setApplicationName("RPA Framework")
    app.setOrganizationName("RPA Team")

    # Закомментируем проблемные атрибуты для Python 3.14
    # app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    # app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    print("✅ Qt приложение создано")

    # Пробуем загрузить основной GUI
    try:
        from presentation.gui.main_window import RPAMainWindow

        print("✅ Основной GUI загружен")

        window = RPAMainWindow()
        window.show()

        print("✅ Окно показано")
        print("=" * 60)
        print("🎉 GUI успешно запущен!")
        print("=" * 60)

        sys.exit(app.exec_())

    except ImportError as e:
        print(f"❌ Ошибка загрузки основного GUI: {e}")
        print("⚠️  Загружаем упрощенную версию...")

        # Загружаем упрощенную версию
        from simple_gui import SimpleRPAGUI

        window = SimpleRPAGUI()
        window.show()

        print("✅ Упрощенный GUI загружен")
        sys.exit(app.exec_())

except Exception as e:
    print(f"❌ Критическая ошибка: {e}")
    import traceback

    traceback.print_exc()

    print("\n" + "=" * 60)
    print("💡 Решение проблем:")
    print("1. Проверьте установку PyQt5: pip install PyQt5")
    print("2. Убедитесь в правильности пути к плагинам Qt")
    print("3. Попробуйте создать новое виртуальное окружение")
    print("=" * 60)

    input("\nНажмите Enter для выхода...")
    sys.exit(1)