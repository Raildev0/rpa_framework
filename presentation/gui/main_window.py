# presentation/gui/main_window.py
import sys
import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QMainWindow, QApplication, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QTextEdit, QTabWidget,
    QGroupBox, QLabel, QStatusBar, QSplitter, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QFont, QTextCursor, QColor, QAction


# Временный логгер для тестирования
class TempLogger:
    def __init__(self):
        self.log_file = 'var/logs/rpa_gui.log'
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    def info(self, message, user_action=None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_msg = f"{timestamp} - INFO - {message}\n"
        if user_action:
            log_msg = f"{timestamp} - INFO - [USER ACTION] {user_action}: {message}\n"

        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_msg)
        print(log_msg.strip())


# Используем временный логгер
logger = TempLogger()


class LogDisplayWidget(QTextEdit):
    """Виджет для отображения логов в реальном времени"""

    COLOR_MAP = {
        'INFO': QColor(0, 0, 0),  # Черный
        'WARNING': QColor(255, 165, 0),  # Оранжевый
        'ERROR': QColor(255, 0, 0),  # Красный
        'DEBUG': QColor(0, 128, 0),  # Зеленый
    }

    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setFont(QFont("Consolas", 10))
        self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)

    def add_log(self, level, message):
        """Добавляет запись лога с цветовым форматированием"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = self.COLOR_MAP.get(level, QColor(0, 0, 0))

        # Форматируем текст
        self.setTextColor(color)
        self.append(f"[{timestamp}] [{level}] {message}")

        # Автопрокрутка
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.setTextCursor(cursor)


class WorkerThread(QThread):
    """Поток для выполнения RPA задач без блокировки GUI"""

    finished = pyqtSignal(str, bool)  # message, success

    def __init__(self, workflow_name):
        super().__init__()
        self.workflow_name = workflow_name

    def run(self):
        """Здесь будет выполняться RPA workflow"""
        try:
            logger.info(f"Начало выполнения workflow: {self.workflow_name}",
                        user_action=f"Запуск {self.workflow_name}")

            # Имитация работы
            import time
            for i in range(5):
                time.sleep(0.5)
                logger.info(f"Шаг {i + 1}/5 workflow {self.workflow_name}")

            self.finished.emit(f"Workflow '{self.workflow_name}' выполнен успешно", True)

        except Exception as e:
            logger.info(f"Ошибка в workflow {self.workflow_name}: {str(e)}")
            self.finished.emit(f"Ошибка: {str(e)}", False)


class RPAMainWindow(QMainWindow):
    """Главное окно RPA Framework"""

    def __init__(self):
        super().__init__()
        self.worker_thread = None
        self.log_widget = None
        self.setup_ui()
        self.setup_menu()

        # Запускаем мониторинг логов
        self.setup_log_monitor()

        logger.info("Инициализация RPA GUI", user_action="Запуск приложения")

    def setup_ui(self):
        """Настройка интерфейса"""
        self.setWindowTitle("RPA Framework - Professional Edition")
        self.setGeometry(100, 100, 1400, 800)

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        main_layout = QHBoxLayout(central_widget)

        # Сплиттер для разделения панелей
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # 1. Левая панель - управление
        left_panel = self.create_control_panel()
        splitter.addWidget(left_panel)

        # 2. Правая панель - логи и мониторинг
        right_panel = self.create_log_panel()
        splitter.addWidget(right_panel)

        # Устанавливаем пропорции
        splitter.setSizes([300, 1100])

        main_layout.addWidget(splitter)

        # Статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Готов к работе")

    def create_control_panel(self):
        """Создает панель управления"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Группа Workflows
        wf_group = QGroupBox("Доступные Workflows")
        wf_layout = QVBoxLayout()

        workflows = [
            ("📄 Обработка документов", "document_processing"),
            ("🌐 Веб-скрапинг", "web_scraping"),
            ("📊 Excel отчеты", "excel_reports"),
            ("🔄 Интеграция с 1С", "1c_integration"),
            ("📧 Email рассылка", "email_sending")
        ]

        for wf_name, wf_id in workflows:
            btn = QPushButton(wf_name)
            btn.setObjectName(wf_id)
            btn.clicked.connect(lambda checked, id=wf_id: self.run_workflow(id))
            wf_layout.addWidget(btn)

        wf_group.setLayout(wf_layout)
        layout.addWidget(wf_group)

        # Группа инструментов
        tools_group = QGroupBox("Инструменты")
        tools_layout = QVBoxLayout()

        tools = [
            ("⚙️ Настройки", self.open_settings),
            ("📈 Мониторинг", self.open_monitoring),
            ("🧹 Очистить логи", self.clear_logs),
            ("📤 Экспорт логов", self.export_logs)
        ]

        for tool_name, callback in tools:
            btn = QPushButton(tool_name)
            btn.clicked.connect(callback)
            tools_layout.addWidget(btn)

        tools_group.setLayout(tools_layout)
        layout.addWidget(tools_group)

        layout.addStretch()
        return panel

    def create_log_panel(self):
        """Создает панель с логами и мониторингом"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Табы
        tabs = QTabWidget()

        # 1. Вкладка логов
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)

        self.log_widget = LogDisplayWidget()
        log_layout.addWidget(self.log_widget)

        # Кнопки управления логами
        log_buttons = QHBoxLayout()
        btn_pause = QPushButton("Пауза")
        btn_pause.clicked.connect(self.toggle_log_pause)
        log_buttons.addWidget(btn_pause)

        log_layout.addLayout(log_buttons)

        # 2. Вкладка аудита действий
        audit_tab = QWidget()
        audit_layout = QVBoxLayout(audit_tab)

        self.audit_table = QTableWidget()
        self.audit_table.setColumnCount(4)
        self.audit_table.setHorizontalHeaderLabels([
            "Время", "Пользователь", "Действие", "Детали"
        ])
        self.audit_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        audit_layout.addWidget(self.audit_table)

        # Добавляем табы
        tabs.addTab(log_tab, "📋 Логи в реальном времени")
        tabs.addTab(audit_tab, "👤 Аудит действий")

        layout.addWidget(tabs)
        return panel

    def setup_menu(self):
        """Создает главное меню"""
        menubar = self.menuBar()

        # Меню File
        file_menu = menubar.addMenu("Файл")

        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Меню Help
        help_menu = menubar.addMenu("Помощь")

        about_action = QAction("О программе", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def setup_log_monitor(self):
        """Настройка мониторинга логов из файла"""
        self.log_timer = QTimer()
        self.log_timer.timeout.connect(self.check_new_logs)
        self.log_timer.start(1000)  # Проверка каждую секунду

        self.last_log_position = 0

    def check_new_logs(self):
        """Проверяет новые записи в лог-файле"""
        try:
            log_file = 'var/logs/rpa_gui.log'
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8') as f:
                    f.seek(self.last_log_position)
                    new_logs = f.readlines()
                    self.last_log_position = f.tell()

                    for log_line in new_logs:
                        self.parse_and_display_log(log_line)
        except Exception as e:
            print(f"Ошибка чтения логов: {e}")

    def parse_and_display_log(self, log_line):
        """Парсит и отображает запись лога"""
        try:
            # Парсим формат: "2024-02-02 10:30:00 - INFO - сообщение"
            if ' - ' in log_line:
                parts = log_line.strip().split(' - ', 3)
                if len(parts) >= 3:
                    timestamp, level, message = parts[0], parts[1], parts[2]
                    if self.log_widget:
                        self.log_widget.add_log(level, message)

                        # Если это действие пользователя, добавляем в таблицу аудита
                        if '[USER ACTION]' in message:
                            self.add_audit_entry(message)
        except Exception as e:
            print(f"Ошибка парсинга лога: {e}")

    def add_audit_entry(self, message):
        """Добавляет запись в таблицу аудита"""
        try:
            # Извлекаем данные из сообщения
            if '[USER ACTION]' in message:
                action_part = message.split('[USER ACTION] ')[1]
                action_parts = action_part.split(': ', 1)

                if len(action_parts) == 2:
                    action, details = action_parts

                    row = self.audit_table.rowCount()
                    self.audit_table.insertRow(row)

                    current_time = datetime.now().strftime("%H:%M:%S")

                    self.audit_table.setItem(row, 0, QTableWidgetItem(current_time))
                    self.audit_table.setItem(row, 1, QTableWidgetItem("Пользователь"))
                    self.audit_table.setItem(row, 2, QTableWidgetItem(action))
                    self.audit_table.setItem(row, 3, QTableWidgetItem(details))
        except Exception as e:
            print(f"Ошибка добавления аудита: {e}")

    def run_workflow(self, workflow_id):
        """Запуск RPA workflow"""
        if self.worker_thread and self.worker_thread.isRunning():
            QMessageBox.warning(self, "Внимание", "Дождитесь завершения текущей задачи")
            return

        logger.info(f"Пользователь запустил workflow: {workflow_id}",
                    user_action=f"Запуск {workflow_id}")

        self.status_bar.showMessage(f"Выполнение {workflow_id}...")

        # Запуск в отдельном потоке
        self.worker_thread = WorkerThread(workflow_id)
        self.worker_thread.finished.connect(self.on_workflow_finished)
        self.worker_thread.start()

    def on_workflow_finished(self, message, success):
        """Обработчик завершения workflow"""
        if success:
            self.status_bar.showMessage("Готов к работе")
            QMessageBox.information(self, "Успех", message)
        else:
            self.status_bar.showMessage("Ошибка выполнения")
            QMessageBox.critical(self, "Ошибка", message)

        logger.info(f"Workflow завершен: {message}")

    def open_settings(self):
        """Открыть настройки"""
        logger.info("Открытие настроек", user_action="Открыть настройки")
        QMessageBox.information(self, "Настройки", "Раздел настроек в разработке")

    def open_monitoring(self):
        """Открыть мониторинг"""
        logger.info("Открытие мониторинга", user_action="Открыть мониторинг")

    def clear_logs(self):
        """Очистить логи"""
        if self.log_widget:
            self.log_widget.clear()
            logger.info("Логи очищены", user_action="Очистка логов")

    def export_logs(self):
        """Экспорт логов"""
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Экспорт логов", "", "Log Files (*.log);;All Files (*)"
        )
        if file_name:
            try:
                with open('var/logs/rpa_gui.log', 'r') as src, open(file_name, 'w') as dst:
                    dst.write(src.read())
                logger.info(f"Логи экспортированы в {file_name}", user_action="Экспорт логов")
                QMessageBox.information(self, "Успех", f"Логи экспортированы в:\n{file_name}")
            except Exception as e:
                logger.info(f"Ошибка экспорта логов: {e}")
                QMessageBox.critical(self, "Ошибка", f"Ошибка экспорта: {e}")

    def toggle_log_pause(self):
        """Пауза/продолжение обновления логов"""
        if self.log_timer.isActive():
            self.log_timer.stop()
            self.status_bar.showMessage("Обновление логов приостановлено")
        else:
            self.log_timer.start(1000)
            self.status_bar.showMessage("Обновление логов возобновлено")

    def show_about(self):
        """Показать информацию о программе"""
        about_text = """
        <h2>RPA Framework</h2>
        <p>Версия 2.0 (Professional Edition)</p>
        <p>PyQt6 GUI с системой аудита и логирования</p>
        <p>Clean Architecture</p>
        <hr>
        <p>© 2024 RPA Development Team</p>
        """
        QMessageBox.about(self, "О программе", about_text)

    def closeEvent(self, event):
        """Обработчик закрытия окна"""
        logger.info("Закрытие приложения", user_action="Выход из программы")

        if self.worker_thread and self.worker_thread.isRunning():
            reply = QMessageBox.question(
                self, 'Внимание',
                'Задача выполняется. Завершить приложение?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.worker_thread.terminate()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """Точка входа GUI приложения"""
    app = QApplication(sys.argv)

    # Устанавливаем стиль
    app.setStyle('Fusion')

    window = RPAMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()