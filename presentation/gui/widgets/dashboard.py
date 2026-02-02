"""
Виджет дашборда
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QGroupBox, QGridLayout, QProgressBar,
    QListWidget, QListWidgetItem, QTextEdit
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor


class DashboardWidget(QWidget):
    """Виджет дашборда"""

    run_rpa_signal = pyqtSignal()
    stop_rpa_signal = pyqtSignal()

    def __init__(self, config, logger):
        super().__init__()
        self.config = config
        self.logger = logger
        self._setup_ui()

    def _setup_ui(self):
        """Настройка UI"""
        main_layout = QVBoxLayout()

        # Верхняя панель: Статус и управление
        top_panel = self._create_top_panel()
        main_layout.addWidget(top_panel)

        # Средняя панель: Быстрые действия
        middle_panel = self._create_middle_panel()
        main_layout.addWidget(middle_panel)

        # Нижняя панель: Последние логи
        bottom_panel = self._create_bottom_panel()
        main_layout.addWidget(bottom_panel)

        self.setLayout(main_layout)

    def _create_top_panel(self):
        """Создание верхней панели"""
        panel = QGroupBox("📊 Статус системы")
        layout = QGridLayout()

        # Информация о системе
        row = 0

        # Статус
        status_label = QLabel("Статус:")
        layout.addWidget(status_label, row, 0)

        self.status_value = QLabel("🟢 Готов")
        self.status_value.setStyleSheet("font-weight: bold; color: green;")
        layout.addWidget(self.status_value, row, 1)

        row += 1

        # Версия
        version_label = QLabel("Версия:")
        layout.addWidget(version_label, row, 0)

        version_value = QLabel(getattr(self.config, 'version', '1.0.0'))
        layout.addWidget(version_value, row, 1)

        row += 1

        # Профиль
        profile_label = QLabel("Профиль:")
        layout.addWidget(profile_label, row, 0)

        if hasattr(self.config, 'additional_config'):
            active_profile = getattr(self.config.additional_config, 'active_profile', 'development')
        else:
            active_profile = 'development'
        profile_value = QLabel(active_profile)
        layout.addWidget(profile_value, row, 1)

        # Кнопки управления
        control_layout = QVBoxLayout()

        self.run_button = QPushButton("▶️ Запустить RPA")
        self.run_button.setToolTip("Запустить выполнение RPA Framework")
        self.run_button.clicked.connect(self.run_rpa_signal.emit)
        control_layout.addWidget(self.run_button)

        self.stop_button = QPushButton("⏹️ Остановить")
        self.stop_button.setToolTip("Остановить выполнение")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_rpa_signal.emit)
        control_layout.addWidget(self.stop_button)

        layout.addLayout(control_layout, 0, 2, 3, 1)

        panel.setLayout(layout)
        return panel

    def _create_middle_panel(self):
        """Создание средней панели быстрых действий"""
        panel = QGroupBox("🚀 Быстрые действия")
        layout = QGridLayout()

        # Создаем кнопки быстрых действий
        actions = [
            ("📝 Просмотр логов", self._open_logs, "Просмотреть последние логи"),
            ("⚙️ Настройки", self._open_settings, "Открыть настройки"),
            ("🔄 Запуск теста", self._run_test, "Запустить тестовый workflow"),
            ("📊 Статистика", self._show_stats, "Показать статистику"),
            ("🔧 Очистка", self._cleanup, "Очистить временные файлы"),
            ("📁 Экспорт", self._export_data, "Экспортировать данные"),
        ]

        row, col = 0, 0
        for text, slot, tooltip in actions:
            btn = QPushButton(text)
            btn.setToolTip(tooltip)
            btn.clicked.connect(slot)
            layout.addWidget(btn, row, col)

            col += 1
            if col > 2:  # 3 колонки
                col = 0
                row += 1

        panel.setLayout(layout)
        return panel

    def _create_bottom_panel(self):
        """Создание нижней панели с последними логами"""
        panel = QGroupBox("📋 Последние логи")
        layout = QVBoxLayout()

        # Создаем список для логов
        self.log_list = QListWidget()
        self.log_list.setMaximumHeight(150)

        # Добавляем примерные логи
        sample_logs = [
            ("INFO", "12:25:20", "RPA_GUI", "GUI инициализирован"),
            ("INFO", "12:25:21", "ConfigLoader", "Конфигурация загружена"),
            ("WARNING", "12:25:22", "ProcessManager", "Процесс notepad.exe не найден"),
            ("INFO", "12:25:23", "RPA_Main", "Запуск RPA Framework"),
        ]

        for level, time, module, message in sample_logs:
            item_text = f"[{level}][{time}][{module}]: {message}"
            item = QListWidgetItem(item_text)

            # Цвета в зависимости от уровня
            if level == "ERROR":
                item.setForeground(QColor(255, 0, 0))
            elif level == "WARNING":
                item.setForeground(QColor(255, 165, 0))
            elif level == "INFO":
                item.setForeground(QColor(0, 128, 0))
            elif level == "DEBUG":
                item.setForeground(QColor(128, 128, 128))

            self.log_list.addItem(item)

        layout.addWidget(self.log_list)

        # Кнопка обновления
        refresh_btn = QPushButton("🔄 Обновить логи")
        refresh_btn.clicked.connect(self._refresh_logs)
        layout.addWidget(refresh_btn)

        panel.setLayout(layout)
        return panel

    def _open_logs(self):
        """Открыть логи"""
        self.logger.info("Открытие логов из дашборда", "Dashboard")
        # В реальной реализации здесь будет переход на вкладку логов

    def _open_settings(self):
        """Открыть настройки"""
        self.logger.info("Открытие настроек из дашборда", "Dashboard")
        # В реальной реализации здесь будет переход на вкладку настроек

    def _run_test(self):
        """Запустить тест"""
        self.logger.info("Запуск теста из дашборда", "Dashboard")
        # Здесь будет запуск тестового workflow

    def _show_stats(self):
        """Показать статистику"""
        self.logger.info("Показать статистику из дашборда", "Dashboard")
        # Здесь будет показ статистики

    def _cleanup(self):
        """Очистка"""
        self.logger.info("Очистка из дашборда", "Dashboard")
        # Здесь будет очистка временных файлов

    def _export_data(self):
        """Экспорт данных"""
        self.logger.info("Экспорт данных из дашборда", "Dashboard")
        # Здесь будет экспорт данных

    def _refresh_logs(self):
        """Обновить логи"""
        self.logger.info("Обновление логов из дашборда", "Dashboard")
        # Здесь будет обновление списка логов

    def update_status(self, status, color="green"):
        """Обновление статуса"""
        self.status_value.setText(status)
        self.status_value.setStyleSheet(f"font-weight: bold; color: {color};")