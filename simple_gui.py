#!/usr/bin/env python3
"""
Минимальный рабочий GUI для быстрого запуска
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

from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget,
                             QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                             QTextEdit, QStatusBar, QMessageBox, QMenuBar,
                             QMenu, QAction, QFileDialog)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from datetime import datetime


class SimpleRPAGUI(QMainWindow):
    """Упрощенный GUI для тестирования"""

    def __init__(self):
        super().__init__()

        # Настройка окна
        self.setWindowTitle("RPA Framework - Simple GUI")
        self.setGeometry(100, 100, 1000, 700)

        # Инициализация
        self._init_logger()

        # Создание интерфейса
        self._create_widgets()
        self._create_menu()
        self._create_statusbar()

        # Запуск таймеров
        self._setup_timers()

    def _init_logger(self):
        """Инициализация логгера"""
        print("Simple GUI initialized")
        self.log_messages = []

    def _create_widgets(self):
        """Создание виджетов"""
        # Создаем вкладки
        self.tab_widget = QTabWidget()

        # Вкладка 1: Главная
        main_tab = self._create_main_tab()
        self.tab_widget.addTab(main_tab, "🏠 Главная")

        # Вкладка 2: Логи
        logs_tab = self._create_logs_tab()
        self.tab_widget.addTab(logs_tab, "📝 Логи")

        # Вкладка 3: Конфигурация
        config_tab = self._create_config_tab()
        self.tab_widget.addTab(config_tab, "⚙️ Конфигурация")

        self.setCentralWidget(self.tab_widget)

    def _create_main_tab(self):
        """Создание главной вкладки"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Заголовок
        title = QLabel("🎉 RPA Framework")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Подзаголовок
        subtitle = QLabel("Швейцарский нож для автоматизации")
        subtitle.setFont(QFont("Arial", 14))
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(30)

        # Статус
        status_frame = QWidget()
        status_layout = QHBoxLayout()

        self.status_label = QLabel("🟢 Система готова")
        self.status_label.setFont(QFont("Arial", 12, QFont.Bold))
        status_layout.addWidget(self.status_label)

        status_layout.addStretch()

        status_frame.setLayout(status_layout)
        layout.addWidget(status_frame)

        layout.addSpacing(20)

        # Кнопки управления
        button_frame = QWidget()
        button_layout = QHBoxLayout()

        self.run_btn = QPushButton("▶️ Запустить RPA")
        self.run_btn.setMinimumHeight(50)
        self.run_btn.setStyleSheet("font-size: 16px;")
        self.run_btn.clicked.connect(self._run_rpa)
        button_layout.addWidget(self.run_btn)

        self.stop_btn = QPushButton("⏹️ Остановить")
        self.stop_btn.setMinimumHeight(50)
        self.stop_btn.setStyleSheet("font-size: 16px;")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop_rpa)
        button_layout.addWidget(self.stop_btn)

        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        layout.addSpacing(30)

        # Быстрые действия
        actions_label = QLabel("🚀 Быстрые действия")
        actions_label.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(actions_label)

        actions_frame = QWidget()
        actions_layout = QVBoxLayout()

        actions = [
            ("📊 Показать системную информацию", self._show_system_info),
            ("📁 Открыть папку проекта", self._open_project_folder),
            ("🧹 Очистить логи", self._clear_logs),
            ("ℹ️ О программе", self._show_about),
        ]

        for text, callback in actions:
            btn = QPushButton(text)
            btn.clicked.connect(callback)
            actions_layout.addWidget(btn)

        actions_frame.setLayout(actions_layout)
        layout.addWidget(actions_frame)

        layout.addStretch()

        widget.setLayout(layout)
        return widget

    def _create_logs_tab(self):
        """Создание вкладки логов"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Панель управления
        control_frame = QWidget()
        control_layout = QHBoxLayout()

        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.clicked.connect(self._refresh_logs)
        control_layout.addWidget(refresh_btn)

        clear_btn = QPushButton("🗑️ Очистить")
        clear_btn.clicked.connect(self._clear_logs)
        control_layout.addWidget(clear_btn)

        control_layout.addStretch()
        control_frame.setLayout(control_layout)
        layout.addWidget(control_frame)

        # Поле для логов
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 10))

        # Добавляем примерные логи
        self.log_text.append("[INFO] Simple GUI запущен")
        self.log_text.append("[INFO] Система инициализирована")
        self.log_text.append("[INFO] Готов к работе")

        layout.addWidget(self.log_text)

        widget.setLayout(layout)
        return widget

    def _create_config_tab(self):
        """Создание вкладки конфигурации"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Панель управления
        control_frame = QWidget()
        control_layout = QHBoxLayout()

        load_btn = QPushButton("📂 Загрузить")
        load_btn.clicked.connect(self._load_config)
        control_layout.addWidget(load_btn)

        save_btn = QPushButton("💾 Сохранить")
        save_btn.clicked.connect(self._save_config)
        control_layout.addWidget(save_btn)

        control_layout.addStretch()
        control_frame.setLayout(control_layout)
        layout.addWidget(control_frame)

        # Редактор конфигурации
        self.config_text = QTextEdit()
        self.config_text.setFont(QFont("Consolas", 10))

        # Пример конфигурации
        example_config = """# Конфигурация RPA Framework
version: "1.0.0"

logging:
  level: "INFO"
  console_output: true
  file_output: true
  log_file_path: "./var/logs/rpa.log"

applications:
  - name: "notepad"
    path: "notepad.exe"

  - name: "calculator"
    path: "calc.exe"

processes:
  max_concurrent: 5
  timeout: 300

additional_config:
  active_profile: "development"
  auto_cleanup: true
  cleanup_interval: 86400"""

        self.config_text.setText(example_config)
        layout.addWidget(self.config_text)

        widget.setLayout(layout)
        return widget

    def _create_menu(self):
        """Создание меню"""
        menubar = self.menuBar()

        # Меню Файл
        file_menu = menubar.addMenu("Файл")

        new_action = QAction("Новый проект", self)
        file_menu.addAction(new_action)

        open_action = QAction("Открыть...", self)
        open_action.triggered.connect(self._open_project)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Меню Вид
        view_menu = menubar.addMenu("Вид")

        refresh_action = QAction("Обновить", self)
        refresh_action.triggered.connect(self._refresh_all)
        view_menu.addAction(refresh_action)

        # Меню Помощь
        help_menu = menubar.addMenu("Помощь")

        about_action = QAction("О программе", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _create_statusbar(self):
        """Создание статусбара"""
        self.statusBar().showMessage("Готов к работе")

        # Время
        self.time_label = QLabel()
        self.statusBar().addPermanentWidget(self.time_label)
        self._update_time()

    def _setup_timers(self):
        """Настройка таймеров"""
        # Таймер для обновления времени
        self.time_timer = QTimer()
        self.time_timer.timeout.connect(self._update_time)
        self.time_timer.start(1000)

    def _update_time(self):
        """Обновление времени в статусбаре"""
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.time_label.setText(f"🕒 {current_time}")

    def _run_rpa(self):
        """Запуск RPA"""
        self.status_label.setText("🟡 Выполняется...")
        self.run_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

        self.log_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] RPA запущен")

        # Имитация работы
        QTimer.singleShot(3000, self._on_rpa_completed)

    def _stop_rpa(self):
        """Остановка RPA"""
        self.status_label.setText("🟢 Остановлено")
        self.run_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

        self.log_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] RPA остановлен")

    def _on_rpa_completed(self):
        """Завершение RPA"""
        self.status_label.setText("🟢 Завершено успешно")
        self.run_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

        self.log_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] RPA завершен")

    def _show_system_info(self):
        """Показать системную информацию"""
        import platform
        import psutil

        info = f"""
Системная информация:
-------------------
ОС: {platform.system()} {platform.release()}
Архитектура: {platform.architecture()[0]}
Процессор: {platform.processor()}
Ядер CPU: {psutil.cpu_count()}
Память: {psutil.virtual_memory().total / (1024 ** 3):.2f} GB
Диск: {psutil.disk_usage('/').total / (1024 ** 3):.2f} GB
Python: {sys.version.split()[0]}
        """

        QMessageBox.information(self, "Системная информация", info.strip())

    def _open_project_folder(self):
        """Открыть папку проекта"""
        try:
            os.startfile(os.getcwd())
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось открыть папку:\n{str(e)}")

    def _clear_logs(self):
        """Очистить логи"""
        reply = QMessageBox.question(
            self, "Очистка логов",
            "Очистить поле логов?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.log_text.clear()
            self.log_text.append("[INFO] Логи очищены")

    def _show_about(self):
        """Показать информацию о программе"""
        about_text = """
RPA Framework v1.0.0

Профессиональная платформа для
Robotic Process Automation

Возможности:
• Автоматизация приложений Windows
• Гибкая система логирования
• Управление конфигурацией
• Мониторинг системы

© 2024 RPA Framework Team
"""
        QMessageBox.about(self, "О программе", about_text)

    def _refresh_logs(self):
        """Обновить логи"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{current_time}] Логи обновлены")
        self.log_text.ensureCursorVisible()

    def _load_config(self):
        """Загрузить конфигурацию"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Загрузить конфигурацию",
            "", "YAML files (*.yaml *.yml);;All files (*.*)"
        )

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.config_text.setText(content)
                self.log_text.append(f"[INFO] Конфигурация загружена из {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить файл:\n{str(e)}")

    def _save_config(self):
        """Сохранить конфигурацию"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить конфигурацию",
            "config.yaml", "YAML files (*.yaml *.yml);;All files (*.*)"
        )

        if file_path:
            try:
                content = self.config_text.toPlainText()
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.log_text.append(f"[INFO] Конфигурация сохранена в {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{str(e)}")

    def _open_project(self):
        """Открыть проект"""
        QMessageBox.information(self, "Открыть проект", "Функция в разработке")

    def _refresh_all(self):
        """Обновить все"""
        self._refresh_logs()
        self._update_time()


def main():
    """Точка входа"""
    app = QApplication(sys.argv)
    app.setApplicationName("RPA Framework")
    app.setOrganizationName("RPA Team")

    window = SimpleRPAGUI()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    print("=" * 60)
    print("Запуск Simple RPA GUI")
    print("=" * 60)
    print(f"Python: {sys.version}")
    print(f"Working dir: {os.getcwd()}")
    print(f"Qt plugin path: {os.environ.get('QT_QPA_PLATFORM_PLUGIN_PATH', 'Not set')}")
    print("=" * 60)

    main()