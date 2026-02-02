"""
Виджет просмотра логов
"""

import os
import re
from datetime import datetime
from pathlib import Path

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QLabel, QComboBox, QLineEdit,
    QCheckBox, QSplitter, QTableWidget, QTableWidgetItem,
    QHeaderView, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QTextCursor, QFont


class LogViewerWidget(QWidget):
    """Виджет для просмотра и управления логами"""

    def __init__(self, logger):
        super().__init__()
        self.logger = logger
        self.log_files = []
        self.current_log_file = None
        self._setup_ui()
        self._setup_timers()
        self._load_log_files()

    def _setup_ui(self):
        """Настройка UI"""
        main_layout = QVBoxLayout()

        # Верхняя панель: Фильтры и управление
        top_panel = self._create_filter_panel()
        main_layout.addWidget(top_panel)

        # Центральная панель: Просмотр логов
        middle_panel = self._create_viewer_panel()
        main_layout.addWidget(middle_panel)

        # Нижняя панель: Статистика
        bottom_panel = self._create_stats_panel()
        main_layout.addWidget(bottom_panel)

        self.setLayout(main_layout)

    def _create_filter_panel(self):
        """Создание панели фильтров"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Выбор файла лога
        layout.addWidget(QLabel("Файл лога:"))

        self.log_file_combo = QComboBox()
        self.log_file_combo.currentTextChanged.connect(self._on_log_file_changed)
        layout.addWidget(self.log_file_combo)

        # Уровень логирования
        layout.addWidget(QLabel("Уровень:"))

        self.level_combo = QComboBox()
        self.level_combo.addItems(["Все", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
        self.level_combo.currentTextChanged.connect(self._filter_logs)
        layout.addWidget(self.level_combo)

        # Поиск
        layout.addWidget(QLabel("Поиск:"))

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите текст для поиска...")
        self.search_input.textChanged.connect(self._filter_logs)
        layout.addWidget(self.search_input)

        # Чекбоксы
        self.auto_scroll_cb = QCheckBox("Автопрокрутка")
        self.auto_scroll_cb.setChecked(True)
        layout.addWidget(self.auto_scroll_cb)

        self.show_timestamp_cb = QCheckBox("Показывать время")
        self.show_timestamp_cb.setChecked(True)
        self.show_timestamp_cb.stateChanged.connect(self._filter_logs)
        layout.addWidget(self.show_timestamp_cb)

        # Кнопки
        self.refresh_btn = QPushButton("🔄 Обновить")
        self.refresh_btn.clicked.connect(self._load_log_files)
        layout.addWidget(self.refresh_btn)

        self.clear_btn = QPushButton("🗑️ Очистить")
        self.clear_btn.clicked.connect(self._clear_logs)
        layout.addWidget(self.clear_btn)

        self.open_folder_btn = QPushButton("📂 Папка")
        self.open_folder_btn.clicked.connect(self._open_log_folder)
        layout.addWidget(self.open_folder_btn)

        panel.setLayout(layout)
        return panel

    def _create_viewer_panel(self):
        """Создание панели просмотра"""
        panel = QWidget()
        layout = QVBoxLayout()

        # Создаем сплиттер для таблицы и детального просмотра
        splitter = QSplitter(Qt.Vertical)

        # Таблица с логами
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(5)
        self.log_table.setHorizontalHeaderLabels(["Время", "Уровень", "Модуль", "Сообщение", "Детали"])
        self.log_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.log_table.setAlternatingRowColors(True)
        self.log_table.itemDoubleClicked.connect(self._show_log_details)
        splitter.addWidget(self.log_table)

        # Детальный просмотр
        self.detail_view = QTextEdit()
        self.detail_view.setReadOnly(True)
        self.detail_view.setMaximumHeight(200)
        splitter.addWidget(self.detail_view)

        layout.addWidget(splitter)
        panel.setLayout(layout)
        return panel

    def _create_stats_panel(self):
        """Создание панели статистики"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Статистика
        self.total_label = QLabel("Всего: 0")
        layout.addWidget(self.total_label)

        self.debug_label = QLabel("DEBUG: 0")
        self.debug_label.setStyleSheet("color: gray;")
        layout.addWidget(self.debug_label)

        self.info_label = QLabel("INFO: 0")
        self.info_label.setStyleSheet("color: green;")
        layout.addWidget(self.info_label)

        self.warning_label = QLabel("WARNING: 0")
        self.warning_label.setStyleSheet("color: orange;")
        layout.addWidget(self.warning_label)

        self.error_label = QLabel("ERROR: 0")
        self.error_label.setStyleSheet("color: red;")
        layout.addWidget(self.error_label)

        self.critical_label = QLabel("CRITICAL: 0")
        self.critical_label.setStyleSheet("color: darkred; font-weight: bold;")
        layout.addWidget(self.critical_label)

        # Информация о файле
        self.file_info_label = QLabel("Файл: не выбран")
        layout.addWidget(self.file_info_label)

        layout.addStretch()

        panel.setLayout(layout)
        return panel

    def _setup_timers(self):
        """Настройка таймеров"""
        # Таймер для автообновления логов
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._auto_refresh_logs)
        self.update_timer.start(5000)  # Каждые 5 секунд

    def _load_log_files(self):
        """Загрузка списка файлов логов"""
        try:
            log_dir = Path('var/logs')
            if not log_dir.exists():
                log_dir.mkdir(parents=True, exist_ok=True)
                return

            self.log_files = list(log_dir.glob('*.log'))
            self.log_file_combo.clear()

            # Добавляем файлы в комбобокс
            for log_file in sorted(self.log_files, key=lambda x: x.stat().st_mtime, reverse=True):
                self.log_file_combo.addItem(f"{log_file.name} ({log_file.stat().st_size} bytes)")

            # Автоматически выбираем последний файл
            if self.log_files and self.log_file_combo.count() > 0:
                self.log_file_combo.setCurrentIndex(0)

        except Exception as e:
            self.logger.error(f"Ошибка загрузки файлов логов: {str(e)}", "LogViewer")

    def _on_log_file_changed(self, text):
        """Обработка изменения выбранного файла"""
        if not text:
            return

        try:
            # Извлекаем имя файла из текста
            match = re.match(r'([^ ]+)', text)
            if match:
                filename = match.group(1)
                log_dir = Path('var/logs')
                self.current_log_file = log_dir / filename
                self._load_log_content()

        except Exception as e:
            self.logger.error(f"Ошибка загрузки файла лога: {str(e)}", "LogViewer")

    def _load_log_content(self):
        """Загрузка содержимого лог-файла"""
        if not self.current_log_file or not self.current_log_file.exists():
            return

        try:
            with open(self.current_log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            self.all_logs = []
            self.log_table.setRowCount(0)

            for i, line in enumerate(lines):
                # Парсим строку лога
                log_entry = self._parse_log_line(line.strip())
                if log_entry:
                    self.all_logs.append(log_entry)

            self._filter_logs()
            self._update_stats()
            self.file_info_label.setText(f"Файл: {self.current_log_file.name} ({len(self.all_logs)} записей)")

        except Exception as e:
            self.logger.error(f"Ошибка чтения лог-файла: {str(e)}", "LogViewer")

    def _parse_log_line(self, line):
        """Парсинг строки лога"""
        # Пример формата: [INFO][12:25:20][RPA_GUI]: GUI инициализирован
        pattern = r'\[(\w+)\]\[(\d{2}:\d{2}:\d{2})\]\s*\[([^\]]+)\]:\s*(.+)'
        match = re.match(pattern, line)

        if match:
            level, time, module, message = match.groups()
            return {
                'level': level,
                'time': time,
                'module': module,
                'message': message,
                'raw': line
            }

        # Альтернативный формат
        pattern2 = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) - (\w+) - (\w+) - \[(\w+)\] (.+)'
        match = re.match(pattern2, line)

        if match:
            timestamp, logger_name, _, module, message = match.groups()
            return {
                'level': 'INFO',
                'time': timestamp[11:],
                'module': module,
                'message': message,
                'raw': line
            }

        return None

    def _filter_logs(self):
        """Фильтрация логов"""
        if not hasattr(self, 'all_logs'):
            return

        selected_level = self.level_combo.currentText()
        search_text = self.search_input.text().lower()

        # Фильтруем логи
        filtered_logs = []
        for log in self.all_logs:
            # Фильтр по уровню
            if selected_level != "Все" and log['level'] != selected_level:
                continue

            # Фильтр по поисковому тексту
            if search_text and search_text not in log['raw'].lower():
                continue

            filtered_logs.append(log)

        # Отображаем в таблице
        self.log_table.setRowCount(len(filtered_logs))

        for row, log in enumerate(filtered_logs):
            # Время
            time_item = QTableWidgetItem(log['time'])
            time_item.setFlags(time_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 0, time_item)

            # Уровень
            level_item = QTableWidgetItem(log['level'])
            level_item.setFlags(level_item.flags() & ~Qt.ItemIsEditable)

            # Цвет в зависимости от уровня
            if log['level'] == 'ERROR':
                level_item.setForeground(QColor(255, 0, 0))
            elif log['level'] == 'WARNING':
                level_item.setForeground(QColor(255, 165, 0))
            elif log['level'] == 'INFO':
                level_item.setForeground(QColor(0, 128, 0))
            elif log['level'] == 'DEBUG':
                level_item.setForeground(QColor(128, 128, 128))
            elif log['level'] == 'CRITICAL':
                level_item.setForeground(QColor(139, 0, 0))
                level_item.setFont(QFont("Arial", 8, QFont.Bold))

            self.log_table.setItem(row, 1, level_item)

            # Модуль
            module_item = QTableWidgetItem(log['module'])
            module_item.setFlags(module_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 2, module_item)

            # Сообщение
            message_item = QTableWidgetItem(log['message'])
            message_item.setFlags(message_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 3, message_item)

            # Детали (полный текст)
            details_item = QTableWidgetItem(log['raw'])
            details_item.setFlags(details_item.flags() & ~Qt.ItemIsEditable)
            self.log_table.setItem(row, 4, details_item)

        # Автопрокрутка вниз
        if self.auto_scroll_cb.isChecked() and filtered_logs:
            self.log_table.scrollToBottom()

        # Обновляем статистику
        self._update_filtered_stats(filtered_logs)

    def _update_stats(self):
        """Обновление статистики"""
        if not hasattr(self, 'all_logs'):
            return

        stats = {
            'TOTAL': len(self.all_logs),
            'DEBUG': 0,
            'INFO': 0,
            'WARNING': 0,
            'ERROR': 0,
            'CRITICAL': 0
        }

        for log in self.all_logs:
            level = log['level']
            if level in stats:
                stats[level] += 1

        self.total_label.setText(f"Всего: {stats['TOTAL']}")
        self.debug_label.setText(f"DEBUG: {stats['DEBUG']}")
        self.info_label.setText(f"INFO: {stats['INFO']}")
        self.warning_label.setText(f"WARNING: {stats['WARNING']}")
        self.error_label.setText(f"ERROR: {stats['ERROR']}")
        self.critical_label.setText(f"CRITICAL: {stats['CRITICAL']}")

    def _update_filtered_stats(self, filtered_logs):
        """Обновление статистики для отфильтрованных логов"""
        stats = {
            'DEBUG': 0,
            'INFO': 0,
            'WARNING': 0,
            'ERROR': 0,
            'CRITICAL': 0
        }

        for log in filtered_logs:
            level = log['level']
            if level in stats:
                stats[level] += 1

        self.debug_label.setText(f"DEBUG: {stats['DEBUG']}")
        self.info_label.setText(f"INFO: {stats['INFO']}")
        self.warning_label.setText(f"WARNING: {stats['WARNING']}")
        self.error_label.setText(f"ERROR: {stats['ERROR']}")
        self.critical_label.setText(f"CRITICAL: {stats['CRITICAL']}")

    def _auto_refresh_logs(self):
        """Автообновление логов"""
        if self.current_log_file and self.current_log_file.exists():
            current_size = self.current_log_file.stat().st_size
            if hasattr(self, 'last_file_size') and current_size != self.last_file_size:
                self._load_log_content()
            self.last_file_size = current_size

    def _clear_logs(self):
        """Очистка текущего лог-файла"""
        if not self.current_log_file:
            return

        reply = QMessageBox.question(
            self, "Подтверждение очистки",
            f"Вы уверены, что хотите очистить файл {self.current_log_file.name}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                with open(self.current_log_file, 'w', encoding='utf-8') as f:
                    f.write("")

                self._load_log_content()
                self.logger.info(f"Файл лога очищен: {self.current_log_file.name}", "LogViewer")

            except Exception as e:
                self.logger.error(f"Ошибка очистки файла лога: {str(e)}", "LogViewer")
                QMessageBox.critical(self, "Ошибка", f"Не удалось очистить файл:\n{str(e)}")

    def _open_log_folder(self):
        """Открытие папки с логами"""
        log_dir = Path('var/logs')
        if log_dir.exists():
            os.startfile(str(log_dir))
        else:
            QMessageBox.warning(self, "Папка не найдена", "Папка с логами не существует")

    def _show_log_details(self, item):
        """Показать детали лога"""
        if item.column() == 4:  # Детали
            self.detail_view.setText(item.text())
        elif item.column() == 3:  # Сообщение
            row = item.row()
            details_item = self.log_table.item(row, 4)
            if details_item:
                self.detail_view.setText(details_item.text())

    def refresh_logs(self):
        """Публичный метод для обновления логов"""
        self._load_log_files()
        if self.current_log_file:
            self._load_log_content()