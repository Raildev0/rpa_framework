"""
Виджет редактора конфигурации
"""

import yaml
from pathlib import Path

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QLabel, QComboBox, QLineEdit,
    QGroupBox, QGridLayout, QFileDialog, QMessageBox,
    QTreeWidget, QTreeWidgetItem, QCheckBox,
    QSplitter, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor


class ConfigEditorWidget(QWidget):
    """Виджет для редактирования конфигурации"""

    config_updated = pyqtSignal(dict)

    def __init__(self, config, logger):
        super().__init__()
        self.config = config
        self.logger = logger
        self._setup_ui()
        self._load_config()

    def _setup_ui(self):
        """Настройка UI"""
        main_layout = QVBoxLayout()

        # Верхняя панель: Управление
        top_panel = self._create_control_panel()
        main_layout.addWidget(top_panel)

        # Центральная панель: Редактор
        editor_panel = self._create_editor_panel()
        main_layout.addWidget(editor_panel)

        self.setLayout(main_layout)

    def _create_control_panel(self):
        """Создание панели управления"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Кнопки управления
        self.load_btn = QPushButton("📂 Загрузить")
        self.load_btn.setToolTip("Загрузить конфигурацию из файла")
        self.load_btn.clicked.connect(self._load_from_file)
        layout.addWidget(self.load_btn)

        self.save_btn = QPushButton("💾 Сохранить")
        self.save_btn.setToolTip("Сохранить конфигурацию")
        self.save_btn.clicked.connect(self._save_config)
        layout.addWidget(self.save_btn)

        self.save_as_btn = QPushButton("💾 Сохранить как...")
        self.save_as_btn.setToolTip("Сохранить конфигурацию в новый файл")
        self.save_as_btn.clicked.connect(self._save_as_config)
        layout.addWidget(self.save_as_btn)

        # Профили
        layout.addWidget(QLabel("Профиль:"))

        self.profile_combo = QComboBox()
        self.profile_combo.addItems(["development", "staging", "production"])
        self.profile_combo.currentTextChanged.connect(self._change_profile)
        layout.addWidget(self.profile_combo)

        # Текущий файл
        self.file_label = QLabel("Файл: не загружен")
        layout.addWidget(self.file_label)

        layout.addStretch()

        panel.setLayout(layout)
        return panel

    def _create_editor_panel(self):
        """Создание панели редактора"""
        panel = QWidget()
        layout = QHBoxLayout()

        # Создаем сплиттер для дерева и редактора
        splitter = QSplitter(Qt.Horizontal)

        # Дерево структуры конфига
        self.config_tree = QTreeWidget()
        self.config_tree.setHeaderLabel("Структура конфигурации")
        self.config_tree.itemClicked.connect(self._on_tree_item_clicked)
        splitter.addWidget(self.config_tree)

        # Редактор YAML
        self.yaml_editor = QTextEdit()
        self.yaml_editor.setFont(QFont("Courier New", 10))
        splitter.addWidget(self.yaml_editor)

        # Форма редактирования
        self.form_editor = self._create_form_editor()
        splitter.addWidget(self.form_editor)

        splitter.setSizes([200, 400, 300])
        layout.addWidget(splitter)

        panel.setLayout(layout)
        return panel

    def _create_form_editor(self):
        """Создание формы для редактирования"""
        panel = QGroupBox("⚙️ Настройки")
        panel_layout = QVBoxLayout()

        # Поля для редактирования
        form_widget = QWidget()
        self.form_layout = QGridLayout()

        # Добавляем примерные поля
        self._add_form_fields()

        form_widget.setLayout(self.form_layout)

        # Прокручиваемый контейнер
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(form_widget)

        panel_layout.addWidget(scroll_area)

        # Кнопка применения
        self.apply_btn = QPushButton("✅ Применить изменения")
        self.apply_btn.clicked.connect(self._apply_form_changes)
        panel_layout.addWidget(self.apply_btn)

        panel.setLayout(panel_layout)
        return panel

    def _add_form_fields(self):
        """Добавление полей в форму"""
        # Очищаем форму
        for i in reversed(range(self.form_layout.count())):
            widget = self.form_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Создаем поля на основе конфига
        row = 0

        if hasattr(self.config, 'logging'):
            logging_group = QLabel("<b>Логирование</b>")
            self.form_layout.addWidget(logging_group, row, 0, 1, 2)
            row += 1

            # Уровень логирования
            self.form_layout.addWidget(QLabel("Уровень:"), row, 0)
            self.log_level_combo = QComboBox()
            self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
            self.form_layout.addWidget(self.log_level_combo, row, 1)
            row += 1

            # Консольный вывод
            self.console_output_cb = QCheckBox("Вывод в консоль")
            self.form_layout.addWidget(self.console_output_cb, row, 0, 1, 2)
            row += 1

            # Файловый вывод
            self.file_output_cb = QCheckBox("Вывод в файл")
            self.form_layout.addWidget(self.file_output_cb, row, 0, 1, 2)
            row += 1

        # Дополнительные настройки
        if hasattr(self.config, 'additional_config'):
            settings_group = QLabel("<b>Дополнительные настройки</b>")
            self.form_layout.addWidget(settings_group, row, 0, 1, 2)
            row += 1

            # Максимальное время выполнения
            self.form_layout.addWidget(QLabel("Макс. время (сек):"), row, 0)
            self.max_exec_time = QLineEdit()
            self.form_layout.addWidget(self.max_exec_time, row, 1)
            row += 1

            # Автоочистка
            self.auto_cleanup_cb = QCheckBox("Автоочистка логов")
            self.form_layout.addWidget(self.auto_cleanup_cb, row, 0, 1, 2)
            row += 1

    def _load_config(self):
        """Загрузка конфигурации"""
        try:
            # Загружаем конфиг в YAML редактор
            config_dict = self._object_to_dict(self.config)
            yaml_text = yaml.dump(config_dict, default_flow_style=False, allow_unicode=True)
            self.yaml_editor.setText(yaml_text)

            # Обновляем дерево
            self._update_config_tree()

            # Обновляем форму
            self._update_form_fields()

            self.logger.info("Конфигурация загружена в редактор", "ConfigEditor")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки конфигурации: {str(e)}", "ConfigEditor")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить конфигурацию:\n{str(e)}")

    def _object_to_dict(self, obj):
        """Преобразование объекта в словарь"""
        if hasattr(obj, '__dict__'):
            result = {}
            for key, value in obj.__dict__.items():
                if not key.startswith('_'):
                    result[key] = self._object_to_dict(value)
            return result
        elif isinstance(obj, list):
            return [self._object_to_dict(item) for item in obj]
        else:
            return obj

    def _update_config_tree(self):
        """Обновление дерева конфигурации"""
        self.config_tree.clear()

        try:
            # Создаем корневую запись
            root_item = QTreeWidgetItem(self.config_tree, ["Конфигурация"])

            # Добавляем основные разделы
            sections = [
                ("Логирование", getattr(self.config, 'logging', {})),
                ("Дополнительно", getattr(self.config, 'additional_config', {}))
            ]

            for section_name, section_data in sections:
                if section_data:
                    section_item = QTreeWidgetItem(root_item, [section_name])
                    self._add_tree_items(section_item, section_data)

            self.config_tree.expandAll()

        except Exception as e:
            self.logger.error(f"Ошибка обновления дерева конфигурации: {str(e)}", "ConfigEditor")

    def _add_tree_items(self, parent_item, data, prefix=""):
        """Добавление элементов в дерево"""
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, dict):
                    item = QTreeWidgetItem(parent_item, [key])
                    self._add_tree_items(item, value, f"{prefix}.{key}")
                elif isinstance(value, list):
                    item = QTreeWidgetItem(parent_item, [f"{key} [{len(value)}]"])
                    for i, item_val in enumerate(value):
                        self._add_tree_items(item, item_val, f"{prefix}.{key}[{i}]")
                else:
                    text = f"{key}: {str(value)[:50]}"
                    if len(str(value)) > 50:
                        text += "..."
                    QTreeWidgetItem(parent_item, [text])

        def _update_form_fields(self):
            """Обновление полей формы"""
            try:
                if hasattr(self.config, 'logging'):
                    # Устанавливаем значения в форму
                    if hasattr(self.config.logging, 'level'):
                        index = self.log_level_combo.findText(self.config.logging.level.upper())
                        if index >= 0:
                            self.log_level_combo.setCurrentIndex(index)

                    # Устанавливаем чекбоксы
                    if hasattr(self.config.logging, 'console_output'):
                        self.console_output_cb.setChecked(self.config.logging.console_output)

                    if hasattr(self.config.logging, 'file_output'):
                        self.file_output_cb.setChecked(self.config.logging.file_output)

                if hasattr(self.config, 'additional_config'):
                    # Максимальное время выполнения
                    if hasattr(self.config.additional_config, 'max_execution_time'):
                        self.max_exec_time.setText(str(self.config.additional_config.max_execution_time))

                    # Автоочистка
                    if hasattr(self.config.additional_config, 'auto_cleanup_logs'):
                        self.auto_cleanup_cb.setChecked(self.config.additional_config.auto_cleanup_logs)

            except Exception as e:
                self.logger.error(f"Ошибка обновления формы: {str(e)}", "ConfigEditor")

        def _on_tree_item_clicked(self, item):
            """Обработка клика по элементу дерева"""
            # Здесь можно реализовать подсветку соответствующего кода в YAML
            pass

        def _load_from_file(self):
            """Загрузка конфигурации из файла"""
            try:
                file_path, _ = QFileDialog.getOpenFileName(
                    self,
                    "Выберите файл конфигурации",
                    str(Path.cwd() / "configs"),
                    "YAML Files (*.yaml *.yml);;All Files (*.*)"
                )

                if file_path:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        yaml_content = f.read()

                    self.yaml_editor.setText(yaml_content)
                    self.file_label.setText(f"Файл: {Path(file_path).name}")
                    self.logger.info(f"Конфигурация загружена из файла: {file_path}", "ConfigEditor")

            except Exception as e:
                self.logger.error(f"Ошибка загрузки файла: {str(e)}", "ConfigEditor")
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить файл:\n{str(e)}")

        def _save_config(self):
            """Сохранение конфигурации"""
            try:
                yaml_text = self.yaml_editor.toPlainText()

                # Пробуем загрузить YAML для проверки синтаксиса
                config_dict = yaml.safe_load(yaml_text)

                # Сохраняем в текущий файл
                if hasattr(self, 'current_config_file'):
                    with open(self.current_config_file, 'w', encoding='utf-8') as f:
                        f.write(yaml_text)

                    self.logger.info(f"Конфигурация сохранена в файл: {self.current_config_file}", "ConfigEditor")
                    QMessageBox.information(self, "Сохранено", "Конфигурация успешно сохранена")

                    # Генерируем сигнал об обновлении
                    self.config_updated.emit(config_dict)
                else:
                    # Если файл не выбран, используем диалог "Сохранить как"
                    self._save_as_config()

            except yaml.YAMLError as e:
                self.logger.error(f"Ошибка YAML: {str(e)}", "ConfigEditor")
                QMessageBox.critical(self, "Ошибка YAML", f"Некорректный синтаксис YAML:\n{str(e)}")
            except Exception as e:
                self.logger.error(f"Ошибка сохранения: {str(e)}", "ConfigEditor")
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить конфигурацию:\n{str(e)}")

        def _save_as_config(self):
            """Сохранение конфигурации в новый файл"""
            try:
                file_path, _ = QFileDialog.getSaveFileName(
                    self,
                    "Сохранить конфигурацию как",
                    str(Path.cwd() / "configs" / "config_custom.yaml"),
                    "YAML Files (*.yaml *.yml);;All Files (*.*)"
                )

                if file_path:
                    yaml_text = self.yaml_editor.toPlainText()

                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(yaml_text)

                    self.current_config_file = file_path
                    self.file_label.setText(f"Файл: {Path(file_path).name}")

                    self.logger.info(f"Конфигурация сохранена в новый файл: {file_path}", "ConfigEditor")
                    QMessageBox.information(self, "Сохранено", f"Конфигурация сохранена в файл:\n{file_path}")

            except Exception as e:
                self.logger.error(f"Ошибка сохранения: {str(e)}", "ConfigEditor")
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить конфигурацию:\n{str(e)}")

        def _change_profile(self, profile):
            """Смена профиля"""
            try:
                # Пытаемся загрузить конфигурацию профиля
                config_file = f"configs/config_{profile}.yaml"
                if Path(config_file).exists():
                    with open(config_file, 'r', encoding='utf-8') as f:
                        yaml_text = f.read()

                    self.yaml_editor.setText(yaml_text)
                    self.file_label.setText(f"Профиль: {profile}")
                    self.logger.info(f"Переключен профиль на: {profile}", "ConfigEditor")

                else:
                    QMessageBox.warning(self, "Профиль не найден", f"Файл профиля {config_file} не найден")

            except Exception as e:
                self.logger.error(f"Ошибка загрузки профиля: {str(e)}", "ConfigEditor")
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить профиль:\n{str(e)}")

        def _apply_form_changes(self):
            """Применение изменений из формы"""
            try:
                # Создаем словарь для YAML
                config_dict = {
                    'version': '1.0.0',
                    'logging': {
                        'level': self.log_level_combo.currentText(),
                        'console_output': self.console_output_cb.isChecked(),
                        'file_output': self.file_output_cb.isChecked()
                    },
                    'additional_config': {
                        'active_profile': self.profile_combo.currentText(),
                        'max_execution_time': int(self.max_exec_time.text() or 3600),
                        'auto_cleanup_logs': self.auto_cleanup_cb.isChecked()
                    }
                }

                # Конвертируем в YAML
                yaml_text = yaml.dump(config_dict, default_flow_style=False, allow_unicode=True)
                self.yaml_editor.setText(yaml_text)

                # Обновляем дерево
                self._update_config_tree()

                self.logger.info("Изменения применены из формы", "ConfigEditor")
                QMessageBox.information(self, "Применено", "Изменения применены успешно")

            except Exception as e:
                self.logger.error(f"Ошибка применения изменений: {str(e)}", "ConfigEditor")
                QMessageBox.critical(self, "Ошибка", f"Не удалось применить изменения:\n{str(e)}")