"""
Виджет менеджера workflows
"""

import os
import json
from datetime import datetime
from pathlib import Path

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QComboBox,
    QLineEdit, QGroupBox, QTreeWidget, QTreeWidgetItem,
    QSplitter, QTextEdit, QProgressBar, QMessageBox,
    QFileDialog, QHeaderView, QMenu, QAction,
    QDialog, QFormLayout, QSpinBox, QCheckBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QColor


class WorkflowManagerWidget(QWidget):
    """Виджет для управления workflows"""

    workflow_started = pyqtSignal(str)
    workflow_stopped = pyqtSignal(str)

    def __init__(self, logger):
        super().__init__()
        self.logger = logger
        self.workflows = []
        self.running_workflows = {}
        self._setup_ui()
        self._load_workflows()
        self._setup_timers()

    def _setup_ui(self):
        """Настройка UI"""
        main_layout = QVBoxLayout()

        # Верхняя панель: Управление
        top_panel = self._create_control_panel()
        main_layout.addWidget(top_panel)

        # Центральная панель: Список и детали
        middle_panel = self._create_workflow_panel()
        main_layout.addWidget(middle_panel)

        # Нижняя панель: Логи выполнения
        bottom_panel = self._create_execution_panel()
        main_layout.addWidget(bottom_panel)

        self.setLayout(main_layout)

    def _create_control_panel(self):
        """Создание панели управления"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Кнопки управления
        self.create_btn = QPushButton("➕ Создать workflow")
        self.create_btn.setToolTip("Создать новый workflow")
        self.create_btn.clicked.connect(self._create_workflow)
        layout.addWidget(self.create_btn)

        self.edit_btn = QPushButton("✏️ Редактировать")
        self.edit_btn.setToolTip("Редактировать выбранный workflow")
        self.edit_btn.clicked.connect(self._edit_workflow)
        layout.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("🗑️ Удалить")
        self.delete_btn.setToolTip("Удалить выбранный workflow")
        self.delete_btn.clicked.connect(self._delete_workflow)
        layout.addWidget(self.delete_btn)

        layout.addStretch()

        # Поиск
        layout.addWidget(QLabel("Поиск:"))

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Название или описание...")
        self.search_input.textChanged.connect(self._filter_workflows)
        layout.addWidget(self.search_input)

        # Обновление
        self.refresh_btn = QPushButton("🔄 Обновить")
        self.refresh_btn.clicked.connect(self._load_workflows)
        layout.addWidget(self.refresh_btn)

        panel.setLayout(layout)
        return panel

    def _create_workflow_panel(self):
        """Создание панели workflows"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Создаем сплиттер
        splitter = QSplitter(Qt.Horizontal)

        # Левая панель: Список workflows
        left_panel = QGroupBox("📋 Workflows")
        left_layout = QVBoxLayout()

        self.workflow_table = QTableWidget()
        self.workflow_table.setColumnCount(6)
        self.workflow_table.setHorizontalHeaderLabels([
            "ID", "Название", "Статус", "Последний запуск", "Продолжительность", "Действия"
        ])
        self.workflow_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        self.workflow_table.setAlternatingRowColors(True)
        self.workflow_table.itemSelectionChanged.connect(self._on_workflow_selected)
        self.workflow_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.workflow_table.customContextMenuRequested.connect(self._show_context_menu)

        left_layout.addWidget(self.workflow_table)

        # Кнопки быстрых действий
        button_layout = QHBoxLayout()

        self.run_btn = QPushButton("▶️ Запустить")
        self.run_btn.setToolTip("Запустить выбранный workflow")
        self.run_btn.clicked.connect(self._run_workflow)
        button_layout.addWidget(self.run_btn)

        self.stop_btn = QPushButton("⏹️ Остановить")
        self.stop_btn.setToolTip("Остановить выбранный workflow")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop_workflow)
        button_layout.addWidget(self.stop_btn)

        self.test_btn = QPushButton("🧪 Тест")
        self.test_btn.setToolTip("Протестировать workflow")
        self.test_btn.clicked.connect(self._test_workflow)
        button_layout.addWidget(self.test_btn)

        left_layout.addLayout(button_layout)

        left_panel.setLayout(left_layout)
        splitter.addWidget(left_panel)

        # Правая панель: Детали workflow
        right_panel = QGroupBox("📄 Детали workflow")
        right_layout = QVBoxLayout()

        self.detail_view = QTextEdit()
        self.detail_view.setReadOnly(True)
        right_layout.addWidget(self.detail_view)

        right_panel.setLayout(right_layout)
        splitter.addWidget(right_panel)

        splitter.setSizes([500, 300])
        layout.addWidget(splitter)

        panel.setLayout(layout)
        return panel

    def _create_execution_panel(self):
        """Создание панели выполнения"""
        panel = QGroupBox("🚀 Выполнение")
        panel_layout = QVBoxLayout()

        # Прогресс-бар
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("Прогресс:"))

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)

        panel_layout.addLayout(progress_layout)

        # Логи выполнения
        self.execution_log = QTextEdit()
        self.execution_log.setReadOnly(True)
        self.execution_log.setMaximumHeight(100)
        panel_layout.addWidget(self.execution_log)

        panel.setLayout(panel_layout)
        return panel

    def _setup_timers(self):
        """Настройка таймеров"""
        # Таймер для обновления статусов
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self._update_workflow_statuses)
        self.status_timer.start(1000)

    def _load_workflows(self):
        """Загрузка workflows"""
        try:
            # Временные данные для демонстрации
            self.workflows = [
                {
                    'id': 'wf_001',
                    'name': 'Обработка документов',
                    'description': 'Автоматическая обработка входящих документов',
                    'status': 'stopped',
                    'last_run': '2024-01-15 14:30:00',
                    'duration': '00:45:23',
                    'steps': [
                        {'name': 'Загрузка файлов', 'type': 'file', 'timeout': 60},
                        {'name': 'Извлечение текста', 'type': 'ocr', 'timeout': 120},
                        {'name': 'Классификация', 'type': 'ai', 'timeout': 30},
                        {'name': 'Сохранение в БД', 'type': 'database', 'timeout': 15}
                    ],
                    'schedule': 'daily',
                    'next_run': '2024-01-16 09:00:00'
                },
                {
                    'id': 'wf_002',
                    'name': 'Синхронизация данных',
                    'description': 'Синхронизация между CRM и ERP системами',
                    'status': 'running',
                    'last_run': '2024-01-15 15:45:00',
                    'duration': '01:15:42',
                    'steps': [
                        {'name': 'Экспорт из CRM', 'type': 'api', 'timeout': 180},
                        {'name': 'Трансформация', 'type': 'transform', 'timeout': 90},
                        {'name': 'Импорт в ERP', 'type': 'api', 'timeout': 120}
                    ],
                    'schedule': 'hourly',
                    'next_run': '2024-01-15 16:45:00'
                },
                {
                    'id': 'wf_003',
                    'name': 'Отчетность',
                    'description': 'Генерация ежедневных отчетов',
                    'status': 'stopped',
                    'last_run': '2024-01-15 23:00:00',
                    'duration': '00:20:15',
                    'steps': [
                        {'name': 'Сбор данных', 'type': 'database', 'timeout': 300},
                        {'name': 'Генерация Excel', 'type': 'report', 'timeout': 120},
                        {'name': 'Отправка email', 'type': 'email', 'timeout': 30}
                    ],
                    'schedule': 'daily',
                    'next_run': '2024-01-16 23:00:00'
                },
                {
                    'id': 'wf_004',
                    'name': 'Мониторинг системы',
                    'description': 'Проверка состояния системы и отправка уведомлений',
                    'status': 'stopped',
                    'last_run': '2024-01-15 10:00:00',
                    'duration': '00:05:30',
                    'steps': [
                        {'name': 'Проверка ресурсов', 'type': 'monitor', 'timeout': 30},
                        {'name': 'Проверка сервисов', 'type': 'service', 'timeout': 60},
                        {'name': 'Отправка уведомлений', 'type': 'notification', 'timeout': 15}
                    ],
                    'schedule': 'every_5_minutes',
                    'next_run': '2024-01-15 10:05:00'
                }
            ]

            self._update_workflow_table()
            self.logger.info(f"Загружено {len(self.workflows)} workflows", "WorkflowManager")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки workflows: {str(e)}", "WorkflowManager")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить workflows:\n{str(e)}")

    def _update_workflow_table(self):
        """Обновление таблицы workflows"""
        self.workflow_table.setRowCount(len(self.workflows))

        for row, wf in enumerate(self.workflows):
            # ID
            id_item = QTableWidgetItem(wf['id'])
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.workflow_table.setItem(row, 0, id_item)

            # Название
            name_item = QTableWidgetItem(wf['name'])
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.workflow_table.setItem(row, 1, name_item)

            # Статус
            status_item = QTableWidgetItem(wf['status'])
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)

            if wf['status'] == 'running':
                status_item.setForeground(QColor(0, 128, 0))
                status_item.setText("🟢 Запущен")
            elif wf['status'] == 'stopped':
                status_item.setForeground(QColor(128, 128, 128))
                status_item.setText("⏹️ Остановлен")
            elif wf['status'] == 'error':
                status_item.setForeground(QColor(255, 0, 0))
                status_item.setText("🔴 Ошибка")
            elif wf['status'] == 'paused':
                status_item.setForeground(QColor(255, 165, 0))
                status_item.setText("⏸️ Пауза")

            self.workflow_table.setItem(row, 2, status_item)

            # Последний запуск
            last_run_item = QTableWidgetItem(wf['last_run'])
            last_run_item.setFlags(last_run_item.flags() & ~Qt.ItemIsEditable)
            self.workflow_table.setItem(row, 3, last_run_item)

            # Продолжительность
            duration_item = QTableWidgetItem(wf['duration'])
            duration_item.setFlags(duration_item.flags() & ~Qt.ItemIsEditable)
            self.workflow_table.setItem(row, 4, duration_item)

            # Действия
            actions_text = f"Шагов: {len(wf['steps'])} | Расписание: {wf['schedule']}"
            actions_item = QTableWidgetItem(actions_text)
            actions_item.setFlags(actions_item.flags() & ~Qt.ItemIsEditable)
            self.workflow_table.setItem(row, 5, actions_item)

    def _filter_workflows(self):
        """Фильтрация workflows"""
        search_text = self.search_input.text().lower()

        for row in range(self.workflow_table.rowCount()):
            should_show = False

            if not search_text:
                should_show = True
            else:
                # Проверяем названия и ID
                name_item = self.workflow_table.item(row, 1)
                id_item = self.workflow_table.item(row, 0)

                if name_item and id_item:
                    name = name_item.text().lower()
                    wf_id = id_item.text().lower()

                    if search_text in name or search_text in wf_id:
                        should_show = True

            self.workflow_table.setRowHidden(row, not should_show)

    def _on_workflow_selected(self):
        """Обработка выбора workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            self.detail_view.setText("Выберите workflow для просмотра деталей")
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            # Формируем текст деталей
            details = f"""
            <h2>{wf['name']}</h2>
            <p><b>ID:</b> {wf['id']}</p>
            <p><b>Описание:</b> {wf['description']}</p>
            <hr>
            <p><b>Статус:</b> {wf['status']}</p>
            <p><b>Последний запуск:</b> {wf['last_run']}</p>
            <p><b>Продолжительность:</b> {wf['duration']}</p>
            <p><b>Расписание:</b> {wf['schedule']}</p>
            <p><b>Следующий запуск:</b> {wf['next_run']}</p>
            <hr>
            <h3>Шаги ({len(wf['steps'])}):</h3>
            <ul>
            """

            for step in wf['steps']:
                details += f"<li><b>{step['name']}</b> ({step['type']}) - timeout: {step['timeout']} сек</li>\n"

            details += "</ul>"

            self.detail_view.setText(details)

            # Обновляем состояние кнопок
            is_running = wf['status'] == 'running'
            self.run_btn.setEnabled(not is_running)
            self.stop_btn.setEnabled(is_running)

    def _show_context_menu(self, position):
        """Показать контекстное меню"""
        menu = QMenu()

        run_action = QAction("▶️ Запустить", self)
        run_action.triggered.connect(self._run_workflow)
        menu.addAction(run_action)

        stop_action = QAction("⏹️ Остановить", self)
        stop_action.triggered.connect(self._stop_workflow)
        menu.addAction(stop_action)

        menu.addSeparator()

        edit_action = QAction("✏️ Редактировать", self)
        edit_action.triggered.connect(self._edit_workflow)
        menu.addAction(edit_action)

        duplicate_action = QAction("📋 Дублировать", self)
        duplicate_action.triggered.connect(self._duplicate_workflow)
        menu.addAction(duplicate_action)

        menu.addSeparator()

        export_action = QAction("📤 Экспортировать", self)
        export_action.triggered.connect(self._export_workflow)
        menu.addAction(export_action)

        menu.exec_(self.workflow_table.viewport().mapToGlobal(position))

    def _run_workflow(self):
        """Запуск workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Предупреждение", "Выберите workflow для запуска")
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            # Логируем запуск
            self.logger.info(f"Запуск workflow: {wf['name']} ({wf['id']})", "WorkflowManager")
            self.workflow_started.emit(wf['id'])

            # Обновляем статус
            wf['status'] = 'running'
            wf['last_run'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Добавляем в список запущенных
            self.running_workflows[wf['id']] = {
                'start_time': datetime.now(),
                'progress': 0
            }

            # Обновляем таблицу
            self._update_workflow_table()

            # Добавляем в лог выполнения
            self._add_execution_log(f"[{datetime.now().strftime('%H:%M:%S')}] Запущен workflow: {wf['name']}")

            # Запускаем симуляцию выполнения
            QTimer.singleShot(1000, lambda: self._simulate_workflow(wf['id']))

            QMessageBox.information(self, "Запуск", f"Workflow '{wf['name']}' запущен")

    def _stop_workflow(self):
        """Остановка workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Предупреждение", "Выберите workflow для остановки")
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            # Логируем остановку
            self.logger.info(f"Остановка workflow: {wf['name']} ({wf['id']})", "WorkflowManager")
            self.workflow_stopped.emit(wf['id'])

            # Обновляем статус
            wf['status'] = 'stopped'

            # Удаляем из списка запущенных
            if wf['id'] in self.running_workflows:
                duration = datetime.now() - self.running_workflows[wf['id']]['start_time']
                wf['duration'] = str(duration).split('.')[0]
                del self.running_workflows[wf['id']]

            # Обновляем таблицу
            self._update_workflow_table()

            # Сбрасываем прогресс
            self.progress_bar.setValue(0)

            # Добавляем в лог выполнения
            self._add_execution_log(f"[{datetime.now().strftime('%H:%M:%S')}] Остановлен workflow: {wf['name']}")

            QMessageBox.information(self, "Остановка", f"Workflow '{wf['name']}' остановлен")

    def _simulate_workflow(self, wf_id):
        """Симуляция выполнения workflow"""
        if wf_id in self.running_workflows:
            progress = self.running_workflows[wf_id]['progress']

            if progress < 100:
                progress += 10
                self.running_workflows[wf_id]['progress'] = progress
                self.progress_bar.setValue(progress)

                # Продолжаем симуляцию
                QTimer.singleShot(500, lambda: self._simulate_workflow(wf_id))
            else:
                # Завершение
                for wf in self.workflows:
                    if wf['id'] == wf_id:
                        wf['status'] = 'stopped'
                        duration = datetime.now() - self.running_workflows[wf_id]['start_time']
                        wf['duration'] = str(duration).split('.')[0]
                        del self.running_workflows[wf_id]

                        self._update_workflow_table()
                        self.progress_bar.setValue(0)

                        self._add_execution_log(f"[{datetime.now().strftime('%H:%M:%S')}] Завершен workflow: {wf['name']}")
                        break

    def _add_execution_log(self, message):
        """Добавление сообщения в лог выполнения"""
        current_log = self.execution_log.toPlainText()
        if len(current_log.split('\n')) > 50:
            current_log = '\n'.join(current_log.split('\n')[-50:])

        current_log += f"\n{message}"
        self.execution_log.setText(current_log)

        # Автопрокрутка вниз
        cursor = self.execution_log.textCursor()
        cursor.movePosition(cursor.End)
        self.execution_log.setTextCursor(cursor)

    def _update_workflow_statuses(self):
        """Обновление статусов workflows"""
        # Здесь будет логика проверки реальных статусов
        pass

    def _create_workflow(self):
        """Создание нового workflow"""
        dialog = WorkflowDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            new_wf = dialog.get_workflow_data()
            new_wf['id'] = f"wf_{len(self.workflows) + 1:03d}"
            new_wf['status'] = 'stopped'
            new_wf['last_run'] = 'Никогда'
            new_wf['duration'] = '00:00:00'

            self.workflows.append(new_wf)
            self._update_workflow_table()

            self.logger.info(f"Создан новый workflow: {new_wf['name']}", "WorkflowManager")
            QMessageBox.information(self, "Создано", f"Workflow '{new_wf['name']}' создан")

    def _edit_workflow(self):
        """Редактирование workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Предупреждение", "Выберите workflow для редактирования")
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            dialog = WorkflowDialog(self, wf)
            if dialog.exec_() == QDialog.Accepted:
                updated_data = dialog.get_workflow_data()
                wf.update(updated_data)
                self._update_workflow_table()

                self.logger.info(f"Отредактирован workflow: {wf['name']}", "WorkflowManager")
                QMessageBox.information(self, "Сохранено", f"Workflow '{wf['name']}' обновлен")

    def _delete_workflow(self):
        """Удаление workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Предупреждение", "Выберите workflow для удаления")
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            reply = QMessageBox.question(
                self, "Подтверждение удаления",
                f"Вы уверены, что хотите удалить workflow '{wf['name']}'?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.workflows.pop(row)
                self._update_workflow_table()

                self.logger.info(f"Удален workflow: {wf['name']}", "WorkflowManager")
                QMessageBox.information(self, "Удалено", f"Workflow '{wf['name']}' удален")

    def _test_workflow(self):
        """Тестирование workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Предупреждение", "Выберите workflow для тестирования")
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            QMessageBox.information(self, "Тестирование", f"Запущено тестирование workflow '{wf['name']}'")
            self.logger.info(f"Тестирование workflow: {wf['name']}", "WorkflowManager")

    def _duplicate_workflow(self):
        """Дублирование workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row].copy()
            wf['id'] = f"wf_{len(self.workflows) + 1:03d}"
            wf['name'] = f"{wf['name']} (копия)"
            wf['status'] = 'stopped'
            wf['last_run'] = 'Никогда'

            self.workflows.append(wf)
            self._update_workflow_table()

    def _export_workflow(self):
        """Экспорт workflow"""
        selected_items = self.workflow_table.selectedItems()
        if not selected_items:
            return

        row = selected_items[0].row()
        if row < len(self.workflows):
            wf = self.workflows[row]

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Экспорт workflow",
                str(Path.cwd() / f"{wf['id']}.json"),
                "JSON Files (*.json);;All Files (*.*)"
            )

            if file_path:
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(wf, f, indent=2, ensure_ascii=False)

                    self.logger.info(f"Экспортирован workflow: {wf['name']} -> {file_path}", "WorkflowManager")
                    QMessageBox.information(self, "Экспорт", f"Workflow экспортирован в файл:\n{file_path}")

                except Exception as e:
                    self.logger.error(f"Ошибка экспорта: {str(e)}", "WorkflowManager")
                    QMessageBox.critical(self, "Ошибка", f"Не удалось экспортировать workflow:\n{str(e)}")


class WorkflowDialog(QDialog):
    """Диалог создания/редактирования workflow"""

    def __init__(self, parent=None, workflow=None):
        super().__init__(parent)
        self.workflow = workflow
        self._setup_ui()

    def _setup_ui(self):
        """Настройка UI"""
        self.setWindowTitle("Workflow" if not self.workflow else "Редактирование Workflow")
        self.setModal(True)

        layout = QVBoxLayout()

        # Форма
        form_layout = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setText(self.workflow['name'] if self.workflow else '')
        form_layout.addRow("Название:", self.name_input)

        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)
        if self.workflow:
            self.description_input.setText(self.workflow['description'])
        form_layout.addRow("Описание:", self.description_input)

        self.schedule_combo = QComboBox()
        self.schedule_combo.addItems([
            "manual", "once", "hourly", "daily",
            "weekly", "monthly", "every_5_minutes", "every_30_minutes"
        ])
        if self.workflow:
            index = self.schedule_combo.findText(self.workflow['schedule'])
            if index >= 0:
                self.schedule_combo.setCurrentIndex(index)
        form_layout.addRow("Расписание:", self.schedule_combo)

        self.timeout_input = QSpinBox()
        self.timeout_input.setRange(60, 86400)
        self.timeout_input.setValue(3600)
        self.timeout_input.setSuffix(" сек")
        form_layout.addRow("Таймаут:", self.timeout_input)

        self.enabled_cb = QCheckBox("Включен")
        self.enabled_cb.setChecked(True)
        form_layout.addRow("", self.enabled_cb)

        layout.addLayout(form_layout)

        # Кнопки
        button_layout = QHBoxLayout()

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)

        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.resize(400, 300)

    def get_workflow_data(self):
        """Получение данных workflow"""
        return {
            'name': self.name_input.text(),
            'description': self.description_input.toPlainText(),
            'schedule': self.schedule_combo.currentText(),
            'timeout': self.timeout_input.value(),
            'enabled': self.enabled_cb.isChecked(),
            'steps': self.workflow['steps'] if self.workflow else []
        }