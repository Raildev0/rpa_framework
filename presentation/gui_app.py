#!/usr/bin/env python3
"""
Основное приложение RPA Framework GUI
"""

import sys
import os
from pathlib import Path

# Добавляем путь к проекту
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

from presentation.gui.main_window import RPAMainWindow


class RPAApplication(QApplication):
    """Основное приложение RPA Framework"""

    def __init__(self, argv):
        super().__init__(argv)

        # Настройка приложения
        self.setApplicationName("RPA Framework")
        self.setOrganizationName("RPA Team")
        self.setApplicationVersion("1.0.0")

        # Создание главного окна
        self.main_window = RPAMainWindow()

        # Таймер для периодических задач
        self.setup_timers()

    def setup_timers(self):
        """Настройка таймеров для фоновых задач"""
        # Таймер для проверки обновлений
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.check_for_updates)
        self.update_timer.start(3600000)  # Каждый час

    def check_for_updates(self):
        """Проверка обновлений"""
        # Здесь будет логика проверки обновлений
        pass

    def run(self):
        """Запуск приложения"""
        self.main_window.show()
        return self.exec_()


def main():
    """Точка входа"""
    try:
        # Проверяем наличие необходимых директорий
        from core.config.settings import Settings
        Settings.ensure_directories()

        # Создаем и запускаем приложение
        app = RPAApplication(sys.argv)
        sys.exit(app.run())

    except Exception as e:
        print(f"Ошибка запуска GUI: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    main()