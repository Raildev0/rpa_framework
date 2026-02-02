"""
Главное окно RPA Framework GUI
"""

import sys
import os
import uuid
from pathlib import Path
from datetime import datetime

from PyQt5.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStatusBar, QMessageBox, QApplication,
    QMenuBar, QMenu, QAction, QFileDialog, QSystemTrayIcon, QStyle,
    QTextEdit, QComboBox, QSplitter
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont, QColor

# Добавляем путь к проекту
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from core.config.config_loader import ConfigLoader
    from core.config.settings import Settings
    from infrastructure.services.logging import LoggerFactory

    from presentation.gui.widgets.dashboard import DashboardWidget
    from presentation.gui.widgets.log_viewer import LogViewerWidget
    from presentation.gui.widgets.config_editor import ConfigEditorWidget
    from presentation.gui.widgets.workflow_manager import WorkflowManagerWidget
    from presentation.gui.widgets.system_monitor import SystemMonitorWidget

    # Пробуем импортировать аудит-логирование
    try:
        from presentation.gui.audit_logger import audit_logger, ActionType, log_action
        AUDIT_ENABLED = True
        print("✅ Аудит-логирование включено")
    except ImportError:
        print("⚠️  Аудит-логирование недоступно")
        AUDIT_ENABLED = False

        # Заглушки
        class ActionType:
            LOGIN = "login"
            LOGOUT = "logout"
            BUTTON_CLICK = "button_click"
            TAB_CHANGE = "tab_change"
            WORKFLOW_RUN = "workflow_run"
            WORKFLOW_STOP = "workflow_stop"
            ERROR = "error"
            INFO = "info"

        class DummyLogger:
            def log_action(self, **kwargs):
                pass

        audit_logger = DummyLogger()

        def log_action(action_type=None, module=""):
            def decorator(func):
                return func
            return decorator

except ImportError as e:
    print(f"⚠️  Ошибка импорта: {e}")
    # Создаем заглушки для тестирования
    class ConfigLoader:
        def load_config(self, path):
            class Config:
                def __init__(self):
                    self.version = "1.0.0"
                    self.logging = type('obj', (object,), {'level': 'INFO'})()
                    self.additional_config = type('obj', (object,), {'active_profile': 'development'})()
            return Config()

    class Settings:
        @staticmethod
        def ensure_directories():
            pass

    class LoggerFactory:
        @staticmethod
        def create_logger(config):
            class Logger:
                def info(self, msg, module=""):
                    print(f"[INFO][{module}] {msg}")
                def error(self, msg, module=""):
                    print(f"[ERROR][{module}] {msg}")
                def warning(self, msg, module=""):
                    print(f"[WARNING][{module}] {msg}")
            return Logger()

    # Заглушки для виджетов
    class DashboardWidget(QWidget):
        def __init__(self, config, logger):
            super().__init__()
            self.logger = logger
            layout = QVBoxLayout()
            label = QLabel("Dashboard Widget")
            layout.addWidget(label)
            self.setLayout(layout)

    class LogViewerWidget(QWidget):
        def __init__(self, logger):
            super().__init__()
            self.logger = logger

    class ConfigEditorWidget(QWidget):
        def __init__(self, config, logger):
            super().__init__()
            self.logger = logger

    class WorkflowManagerWidget(QWidget):
        def __init__(self, logger):
            super().__init__()
            self.logger = logger

    class SystemMonitorWidget(QWidget):
        def __init__(self, logger):
            super().__init__()
            self.logger = logger

    # Заглушки для аудита
    AUDIT_ENABLED = False
    class ActionType:
        LOGIN = "login"
        LOGOUT = "logout"

    class DummyLogger:
        def log_action(self, **kwargs):
            pass

    audit_logger = DummyLogger()

    def log_action(action_type=None, module=""):
        def decorator(func):
            return func
        return decorator


class RPAMainWindow(QMainWindow):
    """Главное окно RPA Framework"""

    def __init__(self):
        super().__init__()

        # Генерируем ID сессии для логирования
        self.session_id = str(uuid.uuid4())

        # Инициализация системы
        self._init_system()

        # Логируем запуск GUI
        if AUDIT_ENABLED:
            audit_logger.log_action(
                action_type=ActionType.LOGIN,
                module="MainWindow",
                details=f"Запуск GUI, сессия: {self.session_id}",
                session_id=self.session_id
            )

        # Настройка окна
        self._setup_window()

        # Создание виджетов
        self._create_widgets()

        # Настройка меню и тулбара
        self._setup_menu()
        self._setup_toolbar()

        # Настройка статусбара
        self._setup_statusbar()

        # Таймеры для обновления
        self._setup_timers()

        # Применяем стили
        self._apply_styles()

        self.logger.info("GUI инициализирован", "RPA_GUI")

    def _init_system(self):
        """Инициализация системы"""
        try:
            # Создание директорий
            Settings.ensure_directories()

            # Загрузка конфигурации
            self.config_loader = ConfigLoader()
            config_file = str(Settings.DEFAULT_CONFIG_FILE)

            if not os.path.exists(config_file):
                config_file = 'configs/config.yaml'

            self.config = self.config_loader.load_config(config_file)

            # Создание логгера для GUI
            logger_config = {
                'type': 'console',
                'level': 'INFO',
                'console_output': False,
                'file_output': True,
                'log_file_path': './var/logs/gui.log'
            }

            self.logger = LoggerFactory.create_logger(logger_config)

        except Exception as e:
            print(f"⚠️  Ошибка инициализации: {e}")
            # Создаем минимальную конфигурацию
            class MinimalConfig:
                def __init__(self):
                    self.version = "1.0.0"
                    self.logging = type('obj', (object,), {'level': 'INFO'})()
                    self.additional_config = type('obj', (object,), {'active_profile': 'development'})()

            self.config = MinimalConfig()

            # Простой логгер
            class SimpleLogger:
                def info(self, msg, module=""):
                    print(f"[INFO][{module}] {msg}")
                def error(self, msg, module=""):
                    print(f"[ERROR][{module}] {msg}")
                def warning(self, msg, module=""):
                    print(f"[WARNING][{module}] {msg}")

            self.logger = SimpleLogger()

    def _setup_window(self):
        """Настройка окна"""
        self.setWindowTitle(f"RPA Framework v{self.config.version}")
        self.setGeometry(100, 100, 1200, 800)

        # Центрируем окно
        screen_geometry = QApplication.desktop().screenGeometry()
        x = (screen_geometry.width() - self.width()) // 2
        y = (screen_geometry.height() - self.height()) // 2
        self.move(x, y)

        # Иконка приложения
        self.setWindowIcon(self.style().standardIcon(QStyle.SP_ComputerIcon))

    def _create_widgets(self):
        """Создание виджетов"""
        # Создаем центральный виджет с вкладками
        self.tab_widget = QTabWidget()

        # Вкладка 1: Дашборд
        self.dashboard_widget = DashboardWidget(self.config, self.logger)
        self.tab_widget.addTab(self.dashboard_widget, "📊 Дашборд")

        # Вкладка 2: Логи
        self.log_viewer_widget = LogViewerWidget(self.logger)
        self.tab_widget.addTab(self.log_viewer_widget, "📝 Логи")

        # Вкладка 3: Конфигурация
        self.config_editor_widget = ConfigEditorWidget(self.config, self.logger)
        self.tab_widget.addTab(self.config_editor_widget, "⚙️ Конфигурация")

        # Вкладка 4: Workflows
        self.workflow_manager_widget = WorkflowManagerWidget(self.logger)
        self.tab_widget.addTab(self.workflow_manager_widget, "🔄 Workflows")

        # Вкладка 5: Мониторинг
        self.system_monitor_widget = SystemMonitorWidget(self.logger)
        self.tab_widget.addTab(self.system_monitor_widget, "📈 Мониторинг")

        # Подключаем сигнал смены вкладки
        self.tab_widget.currentChanged.connect(self._on_tab_changed)

        # Устанавливаем центральный виджет
        self.setCentralWidget(self.tab_widget)

        # Подключаем сигналы от дашборда
        if hasattr(self.dashboard_widget, 'run_rpa_signal'):
            self.dashboard_widget.run_rpa_signal.connect(self._run_rpa_framework)
        if hasattr(self.dashboard_widget, 'stop_rpa_signal'):
            self.dashboard_widget.stop_rpa_signal.connect(self._stop_rpa_framework)

    def _setup_menu(self):
        """Настройка меню"""
        menubar = self.menuBar()

        # Меню Файл
        file_menu = menubar.addMenu("📁 Файл")

        open_action = QAction("📂 Открыть проект", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self._open_project)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        exit_action = QAction("🚪 Выход", self)
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Меню Вид
        view_menu = menubar.addMenu("👁️ Вид")

        refresh_action = QAction("🔄 Обновить", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self._refresh_all)
        view_menu.addAction(refresh_action)

        # Меню Помощь
        help_menu = menubar.addMenu("❓ Помощь")

        about_action = QAction("ℹ️ О программе", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_toolbar(self):
        """Настройка тулбара"""
        toolbar = self.addToolBar("Панель инструментов")
        toolbar.setMovable(False)

        # Кнопка запуска
        self.run_button = QPushButton("▶️ Запустить RPA")
        self.run_button.setToolTip("Запустить RPA Framework")
        self.run_button.clicked.connect(self._run_rpa_framework)
        toolbar.addWidget(self.run_button)

        # Кнопка остановки
        self.stop_button = QPushButton("⏹️ Остановить")
        self.stop_button.setToolTip("Остановить выполнение")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self._stop_rpa_framework)
        toolbar.addWidget(self.stop_button)

        toolbar.addSeparator()

        # Кнопка обновления логов
        refresh_logs_button = QPushButton("🔄 Обновить логи")
        refresh_logs_button.setToolTip("Обновить просмотр логов")
        refresh_logs_button.clicked.connect(self._refresh_logs)
        toolbar.addWidget(refresh_logs_button)

    def _setup_statusbar(self):
        """Настройка статусбара"""
        self.statusBar().showMessage("Готов к работе")

        # Добавляем виджеты в статусбар
        self.status_label = QLabel("🟢 Система готова")
        self.statusBar().addPermanentWidget(self.status_label)

        self.time_label = QLabel("")
        self.statusBar().addPermanentWidget(self.time_label)

    def _setup_timers(self):
        """Настройка таймеров"""
        # Таймер для обновления времени
        self.time_timer = QTimer()
        self.time_timer.timeout.connect(self._update_time)
        self.time_timer.start(1000)

    def _apply_styles(self):
        """Применение стилей"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QTabWidget::pane {
                border: 1px solid #cccccc;
                background-color: white;
            }
            QTabBar::tab {
                padding: 8px 16px;
                margin-right: 2px;
                background-color: #e0e0e0;
                border: 1px solid #cccccc;
                border-bottom: none;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 2px solid #0078d7;
            }
            QPushButton {
                padding: 6px 12px;
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: #f8f8f8;
            }
            QPushButton:hover {
                background-color: #e8e8e8;
            }
            QLabel {
                font-size: 12px;
            }
        """)

    def _update_time(self):
        """Обновление времени в статусбаре"""
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.time_label.setText(f"🕒 {current_time}")

    def _run_rpa_framework(self):
        """Запуск RPA Framework"""
        try:
            if AUDIT_ENABLED:
                audit_logger.log_action(
                    action_type=ActionType.WORKFLOW_RUN,
                    module="MainWindow",
                    details="Запуск RPA Framework из GUI",
                    session_id=self.session_id
                )

            self.logger.info("Запуск RPA Framework из GUI", "RPA_GUI")
            self.run_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.status_label.setText("🟡 Выполняется...")

            QTimer.singleShot(2000, self._on_rpa_completed)

        except Exception as e:
            if AUDIT_ENABLED:
                audit_logger.log_action(
                    action_type=ActionType.ERROR,
                    module="MainWindow",
                    details=f"Ошибка запуска RPA: {str(e)}",
                    session_id=self.session_id
                )
            self.logger.error(f"Ошибка запуска RPA: {str(e)}", "RPA_GUI")
            QMessageBox.critical(self, "Ошибка запуска", str(e))

    def _stop_rpa_framework(self):
        """Остановка RPA Framework"""
        try:
            if AUDIT_ENABLED:
                audit_logger.log_action(
                    action_type=ActionType.WORKFLOW_STOP,
                    module="MainWindow",
                    details="Остановка RPA Framework из GUI",
                    session_id=self.session_id
                )

            self.logger.info("Остановка RPA Framework из GUI", "RPA_GUI")
            self.run_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.status_label.setText("🟢 Остановлено")

        except Exception as e:
            if AUDIT_ENABLED:
                audit_logger.log_action(
                    action_type=ActionType.ERROR,
                    module="MainWindow",
                    details=f"Ошибка остановки RPA: {str(e)}",
                    session_id=self.session_id
                )
            self.logger.error(f"Ошибка остановки RPA: {str(e)}", "RPA_GUI")
            QMessageBox.critical(self, "Ошибка остановки", str(e))

    def _on_rpa_completed(self):
        """Вызывается при завершении RPA"""
        self.run_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("🟢 Завершено успешно")
        self.logger.info("RPA Framework завершил работу", "RPA_GUI")

    def _on_tab_changed(self, index):
        """Обработка смены вкладки"""
        if AUDIT_ENABLED:
            tab_name = self.tab_widget.tabText(index)
            audit_logger.log_action(
                action_type=ActionType.TAB_CHANGE,
                module="MainWindow",
                details=f"Переключение на вкладку: {tab_name}",
                session_id=self.session_id
            )

    def _refresh_logs(self):
        """Обновление логов"""
        if hasattr(self.log_viewer_widget, 'refresh_logs'):
            self.log_viewer_widget.refresh_logs()

    def _open_project(self):
        """Открытие проекта"""
        if AUDIT_ENABLED:
            audit_logger.log_action(
                action_type=ActionType.INFO,
                module="MainWindow",
                details="Открытие диалога выбора проекта",
                session_id=self.session_id
            )

        QMessageBox.information(self, "Открыть проект", "Функция в разработке")

    def _refresh_all(self):
        """Обновление всех виджетов"""
        if hasattr(self.log_viewer_widget, 'refresh_logs'):
            self.log_viewer_widget.refresh_logs()
        if hasattr(self.system_monitor_widget, 'refresh_stats'):
            self.system_monitor_widget.refresh_stats()

        self.statusBar().showMessage("Все виджеты обновлены", 2000)

    def _show_about(self):
        """Показать информацию о программе"""
        about_text = f"""
        <h2>RPA Framework v{self.config.version}</h2>
        <p><b>Швейцарский нож для автоматизации</b></p>
        <p>Профессиональная платформа для Robotic Process Automation</p>
        <hr>
        <p><b>Возможности:</b></p>
        <ul>
            <li>Автоматизация приложений Windows</li>
            <li>Гибкая система логирования</li>
            <li>Профили конфигурации</li>
            <li>Управление workflows</li>
            <li>Мониторинг системы</li>
        </ul>
        <hr>
        <p>© 2024 RPA Framework Team</p>
        """
        QMessageBox.about(self, "О программе", about_text)

    def closeEvent(self, event):
        """Обработка закрытия окна"""
        if AUDIT_ENABLED:
            audit_logger.log_action(
                action_type=ActionType.LOGOUT,
                module="MainWindow",
                details="Закрытие GUI",
                session_id=self.session_id
            )

        reply = QMessageBox.question(
            self, "Подтверждение выхода",
            "Вы уверены, что хотите выйти?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.logger.info("GUI закрыт", "RPA_GUI")
            event.accept()
        else:
            event.ignore()


def main():
    """Точка входа GUI"""
    app = QApplication(sys.argv)
    app.setApplicationName("RPA Framework")
    app.setOrganizationName("RPA Team")

    window = RPAMainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()