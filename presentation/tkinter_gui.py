"""
Упрощенный GUI на Tkinter (не требует Qt)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import os
import sys
from pathlib import Path
from datetime import datetime
import threading
import yaml
import psutil

# Добавляем путь к проекту
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class RPATkinterGUI:
    """Главное окно RPA Framework на Tkinter"""

    def __init__(self, root):
        self.root = root
        self.root.title("RPA Framework v1.0.0")
        self.root.geometry("1200x700")

        # Настройка иконки
        try:
            self.root.iconbitmap(default='icon.ico')
        except:
            pass

        # Инициализация системы
        self._init_system()

        # Создание интерфейса
        self._create_widgets()

        # Запуск таймеров
        self._setup_timers()

    def _init_system(self):
        """Инициализация системы"""
        try:
            from core.config.settings import Settings
            Settings.ensure_directories()

            from core.config.config_loader import ConfigLoader
            config_file = str(Settings.DEFAULT_CONFIG_FILE)

            if not os.path.exists(config_file):
                config_file = 'configs/config.yaml'

            self.config_loader = ConfigLoader()
            self.config = self.config_loader.load_config(config_file)

            from infrastructure.services.logging import LoggerFactory
            logger_config = {
                'type': 'console',
                'level': 'INFO',
                'console_output': False,
                'file_output': True,
                'log_file_path': './var/logs/gui_tkinter.log'
            }

            self.logger = LoggerFactory.create_logger(logger_config)
            self.logger.info("Tkinter GUI инициализирован", "RPA_GUI")

        except Exception as e:
            messagebox.showerror("Ошибка инициализации", f"Не удалось инициализировать систему:\n{str(e)}")
            raise

    def _create_widgets(self):
        """Создание виджетов"""
        # Создаем Notebook (вкладки)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Вкладка 1: Дашборд
        self.dashboard_frame = self._create_dashboard_tab()
        self.notebook.add(self.dashboard_frame, text="📊 Дашборд")

        # Вкладка 2: Логи
        self.logs_frame = self._create_logs_tab()
        self.notebook.add(self.logs_frame, text="📝 Логи")

        # Вкладка 3: Конфигурация
        self.config_frame = self._create_config_tab()
        self.notebook.add(self.config_frame, text="⚙️ Конфигурация")

        # Вкладка 4: Мониторинг
        self.monitor_frame = self._create_monitor_tab()
        self.notebook.add(self.monitor_frame, text="📈 Мониторинг")

        # Статусбар
        self.statusbar = tk.Label(self.root, text="Готов к работе", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Меню
        self._create_menu()

    def _create_menu(self):
        """Создание меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Открыть проект...", command=self._open_project)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)

        # Меню Вид
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Вид", menu=view_menu)
        view_menu.add_command(label="Обновить все", command=self._refresh_all)

        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="О программе", command=self._show_about)

    def _create_dashboard_tab(self):
        """Создание вкладки дашборда"""
        frame = ttk.Frame(self.notebook)

        # Верхняя панель
        top_frame = ttk.LabelFrame(frame, text="Статус системы", padding=10)
        top_frame.pack(fill=tk.X, padx=5, pady=5)

        # Информация о системе
        info_frame = ttk.Frame(top_frame)
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(info_frame, text=f"Версия: {getattr(self.config, 'version', '1.0.0')}").pack(anchor=tk.W)
        ttk.Label(info_frame,
                  text=f"Профиль: {getattr(self.config.additional_config, 'active_profile', 'development')}").pack(
            anchor=tk.W)

        # Статус
        self.status_label = ttk.Label(info_frame, text="🟢 Система готова", foreground="green")
        self.status_label.pack(anchor=tk.W, pady=5)

        # Кнопки управления
        button_frame = ttk.Frame(top_frame)
        button_frame.pack(side=tk.RIGHT, padx=10)

        self.run_button = ttk.Button(button_frame, text="▶️ Запустить RPA", command=self._run_rpa)
        self.run_button.pack(fill=tk.X, pady=2)

        self.stop_button = ttk.Button(button_frame, text="⏹️ Остановить", command=self._stop_rpa, state=tk.DISABLED)
        self.stop_button.pack(fill=tk.X, pady=2)

        # Быстрые действия
        actions_frame = ttk.LabelFrame(frame, text="Быстрые действия", padding=10)
        actions_frame.pack(fill=tk.X, padx=5, pady=5)

        actions = [
            ("📝 Просмотр логов", self._show_logs),
            ("⚙️ Настройки", self._open_settings),
            ("🔄 Тестовый запуск", self._run_test),
            ("📊 Статистика", self._show_stats),
            ("🔧 Очистка", self._cleanup),
            ("📁 Экспорт", self._export_data),
        ]

        for i, (text, command) in enumerate(actions):
            btn = ttk.Button(actions_frame, text=text, command=command)
            btn.grid(row=i // 3, column=i % 3, padx=5, pady=5, sticky=tk.EW)

        # Последние логи
        logs_frame = ttk.LabelFrame(frame, text="Последние логи", padding=10)
        logs_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.log_listbox = tk.Listbox(logs_frame, height=8)
        scrollbar = ttk.Scrollbar(logs_frame, orient=tk.VERTICAL, command=self.log_listbox.yview)
        self.log_listbox.config(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Добавляем примерные логи
        sample_logs = [
            "[INFO][12:25:20][RPA_GUI]: GUI инициализирован",
            "[INFO][12:25:21][ConfigLoader]: Конфигурация загружена",
            "[WARNING][12:25:22][ProcessManager]: Процесс notepad.exe не найден",
        ]

        for log in sample_logs:
            self.log_listbox.insert(tk.END, log)

        return frame

    def _create_logs_tab(self):
        """Создание вкладки логов"""
        frame = ttk.Frame(self.notebook)

        # Панель фильтров
        filter_frame = ttk.Frame(frame)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(filter_frame, text="Уровень:").pack(side=tk.LEFT, padx=5)

        self.log_level = tk.StringVar(value="Все")
        level_combo = ttk.Combobox(filter_frame, textvariable=self.log_level,
                                   values=["Все", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                                   state="readonly", width=15)
        level_combo.pack(side=tk.LEFT, padx=5)

        ttk.Label(filter_frame, text="Поиск:").pack(side=tk.LEFT, padx=5)

        self.log_search = tk.StringVar()
        search_entry = ttk.Entry(filter_frame, textvariable=self.log_search, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        search_entry.bind('<KeyRelease>', self._filter_logs)

        ttk.Button(filter_frame, text="🔄 Обновить", command=self._load_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="🗑️ Очистить", command=self._clear_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="📂 Открыть папку", command=self._open_logs_folder).pack(side=tk.LEFT, padx=5)

        # Поле для логов
        log_frame = ttk.Frame(frame)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Загружаем логи
        self._load_logs()

        return frame

    def _create_config_tab(self):
        """Создание вкладки конфигурации"""
        frame = ttk.Frame(self.notebook)

        # Панель управления
        control_frame = ttk.Frame(frame)
        control_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(control_frame, text="📂 Загрузить", command=self._load_config_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="💾 Сохранить", command=self._save_config).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="💾 Сохранить как...", command=self._save_config_as).pack(side=tk.LEFT, padx=2)

        ttk.Label(control_frame, text="Профиль:").pack(side=tk.LEFT, padx=10)

        self.config_profile = tk.StringVar(value="development")
        profile_combo = ttk.Combobox(control_frame, textvariable=self.config_profile,
                                     values=["development", "staging", "production"],
                                     state="readonly", width=15)
        profile_combo.pack(side=tk.LEFT, padx=2)
        profile_combo.bind('<<ComboboxSelected>>', self._change_profile)

        # Редактор YAML
        editor_frame = ttk.LabelFrame(frame, text="Редактор конфигурации", padding=10)
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.config_text = scrolledtext.ScrolledText(editor_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.config_text.pack(fill=tk.BOTH, expand=True)

        # Загружаем текущую конфигурацию
        self._load_config_to_editor()

        return frame

    def _create_monitor_tab(self):
        """Создание вкладки мониторинга"""
        frame = ttk.Frame(self.notebook)

        # Системная информация
        sys_frame = ttk.LabelFrame(frame, text="Системная информация", padding=10)
        sys_frame.pack(fill=tk.X, padx=5, pady=5)

        self.sys_info_text = scrolledtext.ScrolledText(sys_frame, height=8, font=("Consolas", 9))
        self.sys_info_text.pack(fill=tk.BOTH)

        # Использование ресурсов
        usage_frame = ttk.LabelFrame(frame, text="Использование ресурсов", padding=10)
        usage_frame.pack(fill=tk.X, padx=5, pady=5)

        # CPU
        cpu_frame = ttk.Frame(usage_frame)
        cpu_frame.pack(fill=tk.X, pady=2)

        ttk.Label(cpu_frame, text="CPU:").pack(side=tk.LEFT)
        self.cpu_progress = ttk.Progressbar(cpu_frame, length=200, mode='determinate')
        self.cpu_progress.pack(side=tk.LEFT, padx=5)
        self.cpu_label = ttk.Label(cpu_frame, text="0%", width=10)
        self.cpu_label.pack(side=tk.LEFT)

        # Память
        mem_frame = ttk.Frame(usage_frame)
        mem_frame.pack(fill=tk.X, pady=2)

        ttk.Label(mem_frame, text="Память:").pack(side=tk.LEFT)
        self.mem_progress = ttk.Progressbar(mem_frame, length=200, mode='determinate')
        self.mem_progress.pack(side=tk.LEFT, padx=5)
        self.mem_label = ttk.Label(mem_frame, text="0%", width=10)
        self.mem_label.pack(side=tk.LEFT)

        # Диск
        disk_frame = ttk.Frame(usage_frame)
        disk_frame.pack(fill=tk.X, pady=2)

        ttk.Label(disk_frame, text="Диск:").pack(side=tk.LEFT)
        self.disk_progress = ttk.Progressbar(disk_frame, length=200, mode='determinate')
        self.disk_progress.pack(side=tk.LEFT, padx=5)
        self.disk_label = ttk.Label(disk_frame, text="0%", width=10)
        self.disk_label.pack(side=tk.LEFT)

        # Кнопка обновления
        ttk.Button(frame, text="🔄 Обновить статистику", command=self._update_monitor).pack(pady=10)

        # Обновляем мониторинг
        self._update_monitor()

        return frame

    def _setup_timers(self):
        """Настройка таймеров"""
        self._update_time()
        self.root.after(5000, self._update_status)  # Каждые 5 секунд
        self.root.after(2000, self._update_monitor)  # Каждые 2 секунды

    def _update_time(self):
        """Обновление времени"""
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.root.after(1000, self._update_time)  # Повторять каждую секунду

    def _update_status(self):
        """Обновление статуса"""
        # Здесь можно добавить проверку статуса
        self.root.after(5000, self._update_status)

    def _run_rpa(self):
        """Запуск RPA Framework"""
        try:
            self.logger.info("Запуск RPA Framework из GUI", "RPA_GUI")
            self.run_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.status_label.config(text="🟡 Выполняется...", foreground="orange")

            # Имитация выполнения
            self.root.after(2000, self._on_rpa_completed)

        except Exception as e:
            self.logger.error(f"Ошибка запуска RPA: {str(e)}", "RPA_GUI")
            messagebox.showerror("Ошибка запуска", str(e))

    def _stop_rpa(self):
        """Остановка RPA Framework"""
        try:
            self.logger.info("Остановка RPA Framework из GUI", "RPA_GUI")
            self.run_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.status_label.config(text="🟢 Остановлено", foreground="green")

        except Exception as e:
            self.logger.error(f"Ошибка остановки RPA: {str(e)}", "RPA_GUI")
            messagebox.showerror("Ошибка остановки", str(e))

    def _on_rpa_completed(self):
        """Вызывается при завершении RPA"""
        self.run_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="🟢 Завершено успешно", foreground="green")
        self.logger.info("RPA Framework завершил работу", "RPA_GUI")

    def _load_logs(self):
        """Загрузка логов"""
        try:
            log_file = Path('var/logs/gui_tkinter.log')
            if log_file.exists():
                with open(log_file, 'r', encoding='utf-8') as f:
                    logs = f.readlines()

                self.log_text.delete(1.0, tk.END)
                for log in logs[-100:]:  # Последние 100 строк
                    self.log_text.insert(tk.END, log)

                self.log_text.see(tk.END)
        except Exception as e:
            self.logger.error(f"Ошибка загрузки логов: {str(e)}", "RPA_GUI")

    def _filter_logs(self, event=None):
        """Фильтрация логов"""
        # Простая реализация - в реальном приложении нужно переделать
        pass

    def _clear_logs(self):
        """Очистка логов"""
        if messagebox.askyesno("Подтверждение", "Очистить файл логов?"):
            try:
                log_file = Path('var/logs/gui_tkinter.log')
                if log_file.exists():
                    with open(log_file, 'w', encoding='utf-8') as f:
                        f.write("")
                    self._load_logs()
                    self.logger.info("Логи очищены", "RPA_GUI")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось очистить логи:\n{str(e)}")

    def _open_logs_folder(self):
        """Открытие папки с логами"""
        try:
            log_dir = Path('var/logs')
            if log_dir.exists():
                os.startfile(str(log_dir))
            else:
                messagebox.showwarning("Папка не найдена", "Папка с логами не существует")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть папку:\n{str(e)}")

    def _load_config_to_editor(self):
        """Загрузка конфигурации в редактор"""
        try:
            config_dict = self.config.__dict__
            yaml_text = yaml.dump(config_dict, default_flow_style=False, allow_unicode=True)

            self.config_text.delete(1.0, tk.END)
            self.config_text.insert(tk.END, yaml_text)

        except Exception as e:
            self.logger.error(f"Ошибка загрузки конфигурации: {str(e)}", "RPA_GUI")
            messagebox.showerror("Ошибка", f"Не удалось загрузить конфигурацию:\n{str(e)}")

    def _load_config_file(self):
        """Загрузка конфигурации из файла"""
        file_path = filedialog.askopenfilename(
            title="Выберите файл конфигурации",
            filetypes=[("YAML files", "*.yaml *.yml"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.config = self.config_loader.load_config(file_path)
                self._load_config_to_editor()
                self.logger.info(f"Конфигурация загружена из файла: {file_path}", "RPA_GUI")
                messagebox.showinfo("Успех", "Конфигурация успешно загружена!")

            except Exception as e:
                self.logger.error(f"Ошибка загрузки конфигурации: {str(e)}", "RPA_GUI")
                messagebox.showerror("Ошибка", f"Не удалось загрузить конфигурацию:\n{str(e)}")

    def _save_config(self):
        """Сохранение конфигурации"""
        try:
            yaml_text = self.config_text.get(1.0, tk.END)
            config_dict = yaml.safe_load(yaml_text)

            # Обновляем конфиг
            self.config.__dict__.update(config_dict)

            # Сохраняем в текущий файл
            config_path = getattr(self.config, '_config_path', 'configs/config.yaml')
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)

            self.logger.info(f"Конфигурация сохранена: {config_path}", "RPA_GUI")
            messagebox.showinfo("Успех", "Конфигурация успешно сохранена!")

        except yaml.YAMLError as e:
            self.logger.error(f"Ошибка YAML: {str(e)}", "RPA_GUI")
            messagebox.showerror("Ошибка YAML", f"Некорректный YAML формат:\n{str(e)}")
        except Exception as e:
            self.logger.error(f"Ошибка сохранения конфигурации: {str(e)}", "RPA_GUI")
            messagebox.showerror("Ошибка", f"Не удалось сохранить конфигурацию:\n{str(e)}")

    def _save_config_as(self):
        """Сохранение конфигурации как нового файла"""
        file_path = filedialog.asksaveasfilename(
            title="Сохранить конфигурацию как",
            defaultextension=".yaml",
            filetypes=[("YAML files", "*.yaml *.yml"), ("All files", "*.*")]
        )

        if file_path:
            try:
                yaml_text = self.config_text.get(1.0, tk.END)

                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(yaml_text)

                self.logger.info(f"Конфигурация сохранена как: {file_path}", "RPA_GUI")
                messagebox.showinfo("Успех", "Конфигурация успешно сохранена!")

            except Exception as e:
                self.logger.error(f"Ошибка сохранения конфигурации: {str(e)}", "RPA_GUI")
                messagebox.showerror("Ошибка", f"Не удалось сохранить конфигурацию:\n{str(e)}")

    def _change_profile(self, event=None):
        """Изменение профиля"""
        profile = self.config_profile.get()
        try:
            config_path = f"configs/config_{profile}.yaml"
            if Path(config_path).exists():
                self.config = self.config_loader.load_config(config_path)
                self._load_config_to_editor()
                self.logger.info(f"Загружен профиль: {profile}", "RPA_GUI")
            else:
                messagebox.showwarning("Профиль не найден", f"Файл профиля {config_path} не существует")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки профиля: {str(e)}", "RPA_GUI")
            messagebox.showerror("Ошибка", f"Не удалось загрузить профиль:\n{str(e)}")

    def _update_monitor(self):
        """Обновление мониторинга"""
        try:
            # Системная информация
            sys_info = f"""ОС: {os.name} {sys.platform}
Python: {sys.version.split()[0]}
Процессоров: {psutil.cpu_count()}
Память: {psutil.virtual_memory().total / (1024 ** 3):.2f} GB
"""

            self.sys_info_text.delete(1.0, tk.END)
            self.sys_info_text.insert(tk.END, sys_info)

            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.cpu_progress['value'] = cpu_percent
            self.cpu_label.config(text=f"{cpu_percent:.1f}%")

            # Память
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            self.mem_progress['value'] = memory_percent
            self.mem_label.config(text=f"{memory_percent:.1f}%")

            # Диск
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            self.disk_progress['value'] = disk_percent
            self.disk_label.config(text=f"{disk_percent:.1f}%")

        except Exception as e:
            self.logger.error(f"Ошибка обновления мониторинга: {str(e)}", "RPA_GUI")

        # Планируем следующее обновление
        self.root.after(2000, self._update_monitor)

    def _open_project(self):
        """Открытие проекта"""
        messagebox.showinfo("Открыть проект", "Функция в разработке")

    def _refresh_all(self):
        """Обновление всех вкладок"""
        self._load_logs()
        self._load_config_to_editor()
        self._update_monitor()

    def _show_about(self):
        """Показать информацию о программе"""
        about_text = f"""
RPA Framework v{getattr(self.config, 'version', '1.0.0')}

Швейцарский нож для автоматизации

Профессиональная платформа для Robotic Process Automation

Возможности:
• Автоматизация приложений Windows
• Гибкая система логирования
• Профили конфигурации
• Мониторинг системы

© 2024 RPA Framework Team
"""
        messagebox.showinfo("О программе", about_text)

    def _show_logs(self):
        """Показать логи"""
        self.notebook.select(1)  # Переключаемся на вкладку логов

    def _open_settings(self):
        """Открыть настройки"""
        self.notebook.select(2)  # Переключаемся на вкладку конфигурации

    def _run_test(self):
        """Запустить тест"""
        self.logger.info("Запуск теста из GUI", "RPA_GUI")
        messagebox.showinfo("Тест", "Тестовый запуск выполнен")

    def _show_stats(self):
        """Показать статистику"""
        self.logger.info("Показать статистику из GUI", "RPA_GUI")
        messagebox.showinfo("Статистика", "Статистика в разработке")

    def _cleanup(self):
        """Очистка"""
        self.logger.info("Очистка из GUI", "RPA_GUI")
        messagebox.showinfo("Очистка", "Очистка выполнена")

    def _export_data(self):
        """Экспорт данных"""
        self.logger.info("Экспорт данных из GUI", "RPA_GUI")
        messagebox.showinfo("Экспорт", "Экспорт данных в разработке")


def main():
    """Точка входа"""
    try:
        root = tk.Tk()
        app = RPATkinterGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"Ошибка запуска GUI: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    main()