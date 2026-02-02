"""
Виджет просмотра аудит-логов
"""

import json
from datetime import datetime

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QLabel, QComboBox,
                             QLineEdit, QDateEdit, QGroupBox, QTextEdit,
                             QSplitter, QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt, QDate, QTimer
from PyQt5.QtGui import QColor, QFont


class AuditViewerWidget(QWidget):
    """Виджет для просмотра аудит-логов"""

    def __init__(self, logger):
        super().__init__()
        self.logger = logger
        self._setup_ui()
        self._load_audit_logs()
        self._setup_timers()

    def _setup_ui(self):
        """Настройка UI"""
        main_layout = QVBoxLayout()

        # Панель фильтров
        filter_panel = self._create_filter_panel()
        main_layout.addWidget(filter_panel)

        # Таблица логов
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(7)
        self.log_table.setHorizontalHeaderLabels([
            "Время", "Тип действия", "Модуль", "Пользователь",
            "Детали", "IP", "Сессия"
        ])
        self.log_table.horizontalHeader().setStretchLastSection(True)
        self.log_table.setAlternatingRowColors(True)

        # Детальный просмотр
        detail_panel = QGroupBox("Детали действия")
        detail_layout = QVBoxLayout()
        self.detail_view = QTextEdit()
        self.detail_view.setReadOnly(True)
        detail_layout.addWidget(self.detail_view)
        detail_panel.setLayout(detail_layout)

        # Сплиттер
        splitter = QSplitter(Qt.Vertical)
        splitter.addWidget(self.log_table)
        splitter.addWidget(detail_panel)

        main_layout.addWidget(splitter)

        # Кнопки управления
        button_panel = QWidget()
        button_layout = QHBoxLayout()

        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.clicked.connect(self._load_audit_logs)
        button_layout.addWidget(refresh_btn)

        clear_btn = QPushButton("🗑️ Очистить логи")
        clear_btn.clicked.connect(self._clear_audit_logs)
        button_layout.addWidget(clear_btn)

        export_btn = QPushButton("📁 Экспорт в CSV")
        export_btn.clicked.connect(self._export_to_csv)
        button_layout.addWidget(export_btn)

        stats_btn = QPushButton("📊 Статистика")
        stats_btn.clicked.connect(self._show_stats)
        button_layout.addWidget(stats_btn)

        button_layout.addStretch()
        button_panel.setLayout(button_layout)
        main_layout.addWidget(button_panel)

        self.setLayout(main_layout)

        # Подключаем клик по таблице
        self.log_table.itemClicked.connect(self._on_log_item_clicked)

    def _create_filter_panel(self):
        """Создание панели фильтров"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Тип действия
        layout.addWidget(QLabel("Тип:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "Все", "login", "logout", "button_click", "menu_selection",
            "tab_change", "config_change", "workflow_run", "workflow_stop",
            "process_kill", "file_open", "file_save", "settings_change", "error"
        ])
        self.type_combo.currentTextChanged.connect(self._apply_filters)
        layout.addWidget(self.type_combo)

        # Модуль
        layout.addWidget(QLabel("Модуль:"))
        self.module_combo = QComboBox()
        self.module_combo.addItems(["Все", "MainWindow", "Dashboard", "ConfigEditor",
                                    "WorkflowManager", "SystemMonitor", "LogViewer"])
        self.module_combo.currentTextChanged.connect(self._apply_filters)
        layout.addWidget(self.module_combo)

        # Поиск
        layout.addWidget(QLabel("Поиск:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите текст...")
        self.search_input.textChanged.connect(self._apply_filters)
        layout.addWidget(self.search_input)

        # Дата
        layout.addWidget(QLabel("С:"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-7))
        self.date_from.dateChanged.connect(self._apply_filters)
        layout.addWidget(self.date_from)

        layout.addWidget(QLabel("По:"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.dateChanged.connect(self._apply_filters)
        layout.addWidget(self.date_to)

        panel.setLayout(layout)
        return panel

    def _load_audit_logs(self):
        """Загрузка аудит-логов"""
        try:
            from presentation.gui.audit_logger import audit_logger
            self.all_logs = audit_logger.get_recent_actions(limit=1000)
            self._apply_filters()

            self.logger.info("Аудит-логи загружены", "AuditViewer")
        except Exception as e:
            self.logger.error(f"Ошибка загрузки аудит-логов: {str(e)}", "AuditViewer")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить аудит-логи:\n{str(e)}")

    def _apply_filters(self):
        """Применение фильтров"""
        if not hasattr(self, 'all_logs'):
            return

        filtered_logs = []

        for log in self.all_logs:
            # Фильтр по типу
            selected_type = self.type_combo.currentText()
            if selected_type != "Все" and log['action_type'] != selected_type:
                continue

            # Фильтр по модулю
            selected_module = self.module_combo.currentText()
            if selected_module != "Все" and log['module'] != selected_module:
                continue

            # Фильтр по поиску
            search_text = self.search_input.text().lower()
            if search_text:
                search_fields = [
                    log.get('action_type', ''),
                    log.get('module', ''),
                    log.get('details', ''),
                    log.get('user', '')
                ]
                if not any(search_text in str(field).lower() for field in search_fields):
                    continue

            # Фильтр по дате
            try:
                log_date = datetime.fromisoformat(log['timestamp']).date()
                date_from = self.date_from.date().toPyDate()
                date_to = self.date_to.date().toPyDate()

                if not (date_from <= log_date <= date_to):
                    continue
            except:
                pass

            filtered_logs.append(log)

        # Отображаем в таблице
        self._display_logs(filtered_logs)

    def _display_logs(self, logs):
        """Отображение логов в таблице"""
        self.log_table.setRowCount(len(logs))

        for row, log in enumerate(logs):
            # Время
            time_item = QTableWidgetItem(log['timestamp'][11:19] if len(log['timestamp']) > 10 else log['timestamp'])
            time_item.setFlags(time_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 0, time_item)

            # Тип действия
            type_item = QTableWidgetItem(log['action_type'])
            type_item.setFlags(type_item.flags() & ~Qt.ItemIsEditable)

            # Цвет в зависимости от типа
            if log['action_type'] == 'error':
                type_item.setForeground(QColor(255, 0, 0))
            elif log['action_type'] in ['workflow_run', 'file_save']:
                type_item.setForeground(QColor(0, 128, 0))
            elif log['action_type'] in ['button_click', 'menu_selection']:
                type_item.setForeground(QColor(0, 0, 255))

            self.log_table.setItem(row, 1, type_item)

            # Модуль
            module_item = QTableWidgetItem(log['module'])
            module_item.setFlags(module_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 2, module_item)

            # Пользователь
            user_item = QTableWidgetItem(log.get('user', 'system'))
            user_item.setFlags(user_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 3, user_item)

            # Детали
            details_item = QTableWidgetItem(
                log['details'][:100] + "..." if len(log['details']) > 100 else log['details'])
            details_item.setFlags(details_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 4, details_item)

            # IP
            ip_item = QTableWidgetItem(log.get('ip_address', '127.0.0.1'))
            ip_item.setFlags(ip_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 5, ip_item)

            # Сессия
            session_item = QTableWidgetItem(log.get('session_id', '')[:8])
            session_item.setFlags(session_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 6, session_item)

    def _on_log_item_clicked(self, item):
        """Обработка клика по логу"""
        row = item.row()

        if hasattr(self, 'all_logs'):
            log = None
            log_id = self.log_table.item(row, 0).text()

            # Находим полную запись
            for l in self.all_logs:
                if l['timestamp'][11:19] == log_id or l['timestamp'] == log_id:
                    log = l
                    break

            if log:
                # Форматируем детали
                details = f"""
                Время: {log['timestamp']}
                Тип действия: {log['action_type']}
                Модуль: {log['module']}
                Пользователь: {log.get('user', 'system')}
                IP адрес: {log.get('ip_address', '127.0.0.1')}
                ID сессии: {log.get('session_id', '')}

                Детали:
                {log['details']}
                """
                self.detail_view.setText(details.strip())

    def _clear_audit_logs(self):
        """Очистка аудит-логов"""
        reply = QMessageBox.question(
            self, "Подтверждение",
            "Очистить все аудит-логи?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                from presentation.gui.audit_logger import audit_logger
                audit_logger.clear_logs()
                self._load_audit_logs()

                self.logger.info("Аудит-логи очищены", "AuditViewer")
                QMessageBox.information(self, "Успех", "Аудит-логи очищены")

            except Exception as e:
                self.logger.error(f"Ошибка очистки аудит-логов: {str(e)}", "AuditViewer")
                QMessageBox.critical(self, "Ошибка", f"Не удалось очистить логи:\n{str(e)}")

    def _export_to_csv(self):
        """Экспорт в CSV"""
        try:
            import csv
            from PyQt5.QtWidgets import QFileDialog

            file_path, _ = QFileDialog.getSaveFileName(
                self, "Экспорт аудит-логов",
                f"audit_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "CSV files (*.csv);;All files (*.*)"
            )

            if file_path:
                from presentation.gui.audit_logger import audit_logger
                logs = audit_logger.get_recent_actions(limit=10000)

                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['timestamp', 'action_type', 'module', 'user',
                                     'details', 'ip_address', 'session_id'])

                    for log in logs:
                        writer.writerow([
                            log['timestamp'],
                            log['action_type'],
                            log['module'],
                            log.get('user', 'system'),
                            log['details'],
                            log.get('ip_address', '127.0.0.1'),
                            log.get('session_id', '')
                        ])

                self.logger.info(f"Аудит-логи экспортированы в {file_path}", "AuditViewer")
                QMessageBox.information(self, "Успех", f"Логи экспортированы в:\n{file_path}")

        except Exception as e:
            self.logger.error(f"Ошибка экспорта: {str(e)}", "AuditViewer")
            QMessageBox.critical(self, "Ошибка", f"Не удалось экспортировать логи:\n{str(e)}")

    def _show_stats(self):
        """Показать статистику"""
        try:
            from presentation.gui.audit_logger import audit_logger
            logs = audit_logger.get_recent_actions(limit=10000)

            if not logs:
                QMessageBox.information(self, "Статистика", "Нет данных для анализа")
                return

            # Статистика
            total = len(logs)
            by_type = {}
            by_module = {}
            by_user = {}

            for log in logs:
                # По типу
                action_type = log['action_type']
                by_type[action_type] = by_type.get(action_type, 0) + 1

                # По модулю
                module = log['module']
                by_module[module] = by_module.get(module, 0) + 1

                # По пользователю
                user = log.get('user', 'system')
                by_user[user] = by_user.get(user, 0) + 1

            # Формируем отчет
            report = f"📊 Статистика аудит-логов\n"
            report += f"=" * 40 + "\n"
            report += f"Всего записей: {total}\n"
            report += f"Период: {logs[0]['timestamp'][:10]} - {logs[-1]['timestamp'][:10]}\n\n"

            report += "📈 По типам действий:\n"
            for action_type, count in sorted(by_type.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total) * 100
                report += f"  {action_type}: {count} ({percentage:.1f}%)\n"

            report += "\n🏢 По модулям:\n"
            for module, count in sorted(by_module.items(), key=lambda x: x[1], reverse=True)[:10]:
                percentage = (count / total) * 100
                report += f"  {module}: {count} ({percentage:.1f}%)\n"

            report += "\n👤 По пользователям:\n"
            for user, count in sorted(by_user.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total) * 100
                report += f"  {user}: {count} ({percentage:.1f}%)\n"

            # Показываем в диалоге
            dialog = QMessageBox(self)
            dialog.setWindowTitle("Статистика аудит-логов")
            dialog.setText(report)
            dialog.setIcon(QMessageBox.Information)
            dialog.exec_()

        except Exception as e:
            self.logger.error(f"Ошибка статистики: {str(e)}", "AuditViewer")
            QMessageBox.critical(self, "Ошибка", f"Не удалось сформировать статистику:\n{str(e)}")

    def _setup_timers(self):
        """Настройка таймеров"""
        # Автообновление каждые 30 секунд
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._load_audit_logs)
        self.update_timer.start(30000)