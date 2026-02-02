"""
Виджет мониторинга системы
"""

import psutil
import platform
from datetime import datetime

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QGroupBox, QGridLayout, QProgressBar,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QSplitter, QTabWidget
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor


class SystemMonitorWidget(QWidget):
    """Виджет мониторинга системы"""

    def __init__(self, logger):
        super().__init__()
        self.logger = logger
        self._setup_ui()
        self._setup_timers()
        self._update_system_info()

    def _setup_ui(self):
        """Настройка UI"""
        main_layout = QVBoxLayout()

        # Верхняя панель: Общая информация
        top_panel = self._create_system_info_panel()
        main_layout.addWidget(top_panel)

        # Центральная панель: Вкладки с детальной информацией
        middle_panel = self._create_detailed_panel()
        main_layout.addWidget(middle_panel)

        self.setLayout(main_layout)

    def _create_system_info_panel(self):
        """Создание панели общей информации"""
        panel = QGroupBox("💻 Системная информация")
        layout = QGridLayout()

        # Заголовки
        headers = ["Параметр", "Значение", "Статус"]
        for col, header in enumerate(headers):
            label = QLabel(f"<b>{header}</b>")
            layout.addWidget(label, 0, col)

        # Данные будут заполнены динамически
        self.system_labels = {}

        row = 1
        # Время работы системы
        self.system_labels['uptime'] = QLabel("")
        layout.addWidget(QLabel("Время работы:"), row, 0)
        layout.addWidget(self.system_labels['uptime'], row, 1)
        row += 1

        # Загрузка CPU
        self.system_labels['cpu'] = QLabel("")
        layout.addWidget(QLabel("Загрузка CPU:"), row, 0)
        layout.addWidget(self.system_labels['cpu'], row, 1)

        self.cpu_bar = QProgressBar()
        self.cpu_bar.setTextVisible(True)
        layout.addWidget(self.cpu_bar, row, 2)
        row += 1

        # Использование памяти
        self.system_labels['memory'] = QLabel("")
        layout.addWidget(QLabel("Память:"), row, 0)
        layout.addWidget(self.system_labels['memory'], row, 1)

        self.memory_bar = QProgressBar()
        self.memory_bar.setTextVisible(True)
        layout.addWidget(self.memory_bar, row, 2)
        row += 1

        # Дисковое пространство
        self.system_labels['disk'] = QLabel("")
        layout.addWidget(QLabel("Диск (C:):"), row, 0)
        layout.addWidget(self.system_labels['disk'], row, 1)

        self.disk_bar = QProgressBar()
        self.disk_bar.setTextVisible(True)
        layout.addWidget(self.disk_bar, row, 2)
        row += 1

        # Сеть
        self.system_labels['network'] = QLabel("")
        layout.addWidget(QLabel("Сеть:"), row, 0)
        layout.addWidget(self.system_labels['network'], row, 1)
        row += 1

        # Кнопки
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton("🔄 Обновить")
        self.refresh_btn.clicked.connect(self._update_system_info)
        button_layout.addWidget(self.refresh_btn)

        self.details_btn = QPushButton("📊 Подробнее")
        self.details_btn.clicked.connect(self._show_detailed_info)
        button_layout.addWidget(self.details_btn)

        layout.addLayout(button_layout, row, 0, 1, 3)

        panel.setLayout(layout)
        return panel

    def _create_detailed_panel(self):
        """Создание панели с детальной информацией"""
        panel = QTabWidget()

        # Вкладка 1: Процессы
        self.process_tab = self._create_process_tab()
        panel.addTab(self.process_tab, "📋 Процессы")

        # Вкладка 2: Диски
        self.disk_tab = self._create_disk_tab()
        panel.addTab(self.disk_tab, "💾 Диски")

        # Вкладка 3: Сеть
        self.network_tab = self._create_network_tab()
        panel.addTab(self.network_tab, "🌐 Сеть")

        # Вкладка 4: Системные службы
        self.services_tab = self._create_services_tab()
        panel.addTab(self.services_tab, "⚙️ Службы")

        return panel

    def _create_process_tab(self):
        """Создание вкладки процессов"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Таблица процессов
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(6)
        self.process_table.setHorizontalHeaderLabels([
            "PID", "Имя", "Пользователь", "CPU %", "Память %", "Статус"
        ])
        self.process_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.process_table.setSortingEnabled(True)
        layout.addWidget(self.process_table)

        # Кнопки управления
        button_layout = QHBoxLayout()

        self.kill_btn = QPushButton("🗑️ Завершить процесс")
        self.kill_btn.clicked.connect(self._kill_process)
        button_layout.addWidget(self.kill_btn)

        self.refresh_process_btn = QPushButton("🔄 Обновить список")
        self.refresh_process_btn.clicked.connect(self._update_process_list)
        button_layout.addWidget(self.refresh_process_btn)

        layout.addLayout(button_layout)

        widget.setLayout(layout)
        return widget

    def _create_disk_tab(self):
        """Создание вкладки дисков"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Таблица дисков
        self.disk_table = QTableWidget()
        self.disk_table.setColumnCount(6)
        self.disk_table.setHorizontalHeaderLabels([
            "Устройство", "Точка монтирования", "Тип", "Всего", "Использовано", "Свободно"
        ])
        self.disk_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.disk_table)

        widget.setLayout(layout)
        return widget

    def _create_network_tab(self):
        """Создание вкладки сети"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Таблица сетевых интерфейсов
        self.network_table = QTableWidget()
        self.network_table.setColumnCount(6)
        self.network_table.setHorizontalHeaderLabels([
            "Интерфейс", "IP адрес", "Статус", "Отправлено", "Получено", "Ошибки"
        ])
        self.network_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.network_table)

        widget.setLayout(layout)
        return widget

    def _create_services_tab(self):
        """Создание вкладки служб"""
        widget = QWidget()
        layout = QVBoxLayout()

        # Таблица служб
        self.services_table = QTableWidget()
        self.services_table.setColumnCount(4)
        self.services_table.setHorizontalHeaderLabels([
            "Имя службы", "Статус", "Тип запуска", "Путь"
        ])
        self.services_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        layout.addWidget(self.services_table)

        widget.setLayout(layout)
        return widget

    def _setup_timers(self):
        """Настройка таймеров"""
        # Таймер для обновления информации
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_system_info)
        self.update_timer.start(2000)  # Каждые 2 секунды

    def _update_system_info(self):
        """Обновление системной информации"""
        try:
            # Время работы системы
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            days = uptime.days
            hours, remainder = divmod(uptime.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            uptime_str = f"{days}d {hours}h {minutes}m {seconds}s"
            self.system_labels['uptime'].setText(uptime_str)

            # Загрузка CPU
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.system_labels['cpu'].setText(f"{cpu_percent:.1f}%")
            self.cpu_bar.setValue(int(cpu_percent))

            # Цвет прогресс-бара CPU
            if cpu_percent < 50:
                self.cpu_bar.setStyleSheet("QProgressBar::chunk { background-color: #4CAF50; }")
            elif cpu_percent < 80:
                self.cpu_bar.setStyleSheet("QProgressBar::chunk { background-color: #FFC107; }")
            else:
                self.cpu_bar.setStyleSheet("QProgressBar::chunk { background-color: #F44336; }")

            # Использование памяти
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used_gb = memory.used / (1024 ** 3)
            memory_total_gb = memory.total / (1024 ** 3)

            self.system_labels['memory'].setText(
                f"{memory_percent:.1f}% ({memory_used_gb:.1f} ГБ / {memory_total_gb:.1f} ГБ)"
            )
            self.memory_bar.setValue(int(memory_percent))

            # Цвет прогресс-бара памяти
            if memory_percent < 70:
                self.memory_bar.setStyleSheet("QProgressBar::chunk { background-color: #4CAF50; }")
            elif memory_percent < 90:
                self.memory_bar.setStyleSheet("QProgressBar::chunk { background-color: #FFC107; }")
            else:
                self.memory_bar.setStyleSheet("QProgressBar::chunk { background-color: #F44336; }")

            # Дисковое пространство (основной диск)
            try:
                disk = psutil.disk_usage('C:\\' if platform.system() == 'Windows' else '/')
                disk_percent = disk.percent
                disk_used_gb = disk.used / (1024 ** 3)
                disk_total_gb = disk.total / (1024 ** 3)

                self.system_labels['disk'].setText(
                    f"{disk_percent:.1f}% ({disk_used_gb:.1f} ГБ / {disk_total_gb:.1f} ГБ)"
                )
                self.disk_bar.setValue(int(disk_percent))

                # Цвет прогресс-бара диска
                if disk_percent < 80:
                    self.disk_bar.setStyleSheet("QProgressBar::chunk { background-color: #4CAF50; }")
                elif disk_percent < 95:
                    self.disk_bar.setStyleSheet("QProgressBar::chunk { background-color: #FFC107; }")
                else:
                    self.disk_bar.setStyleSheet("QProgressBar::chunk { background-color: #F44336; }")
            except Exception as e:
                self.system_labels['disk'].setText("Недоступно")
                self.disk_bar.setValue(0)

            # Сетевая активность
            net_io = psutil.net_io_counters()
            sent_mb = net_io.bytes_sent / (1024 ** 2)
            recv_mb = net_io.bytes_recv / (1024 ** 2)

            self.system_labels['network'].setText(
                f"Отправлено: {sent_mb:.1f} МБ | Получено: {recv_mb:.1f} МБ"
            )

            # Обновляем списки процессов, дисков и сети
            self._update_process_list()
            self._update_disk_list()
            self._update_network_list()

            # Обновляем список служб (реже)
            if not hasattr(self, 'services_updated') or self.services_updated > 10:
                self._update_services_list()
                self.services_updated = 0
            else:
                self.services_updated += 1

        except Exception as e:
            self.logger.error(f"Ошибка обновления системной информации: {str(e)}", "SystemMonitor")

    def _update_process_list(self):
        """Обновление списка процессов"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue

            # Сортируем по использованию CPU
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)

            # Ограничиваем количество отображаемых процессов
            processes = processes[:50]

            self.process_table.setRowCount(len(processes))

            for row, proc in enumerate(processes):
                # PID
                pid_item = QTableWidgetItem(str(proc['pid']))
                pid_item.setFlags(pid_item.flags() & ~Qt.ItemIsEditable)
                self.process_table.setItem(row, 0, pid_item)

                # Имя
                name_item = QTableWidgetItem(proc['name'] or 'N/A')
                name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
                self.process_table.setItem(row, 1, name_item)

                # Пользователь
                user_item = QTableWidgetItem(proc['username'] or 'N/A')
                user_item.setFlags(user_item.flags() & ~Qt.ItemIsEditable)
                self.process_table.setItem(row, 2, user_item)

                # CPU %
                cpu_item = QTableWidgetItem(f"{proc['cpu_percent'] or 0:.1f}")
                cpu_item.setFlags(cpu_item.flags() & ~Qt.ItemIsEditable)
                self.process_table.setItem(row, 3, cpu_item)

                # Память %
                mem_item = QTableWidgetItem(f"{proc['memory_percent'] or 0:.1f}")
                mem_item.setFlags(mem_item.flags() & ~Qt.ItemIsEditable)

                # Цвет в зависимости от использования памяти
                mem_percent = proc['memory_percent'] or 0
                if mem_percent > 10:
                    mem_item.setForeground(QColor(255, 0, 0))
                elif mem_percent > 5:
                    mem_item.setForeground(QColor(255, 165, 0))

                self.process_table.setItem(row, 4, mem_item)

                # Статус
                status_item = QTableWidgetItem(proc['status'] or 'N/A')
                status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)

                if proc['status'] == 'running':
                    status_item.setForeground(QColor(0, 128, 0))
                elif proc['status'] == 'sleeping':
                    status_item.setForeground(QColor(128, 128, 128))
                elif proc['status'] == 'stopped':
                    status_item.setForeground(QColor(255, 0, 0))

                self.process_table.setItem(row, 5, status_item)

        except Exception as e:
            self.logger.error(f"Ошибка обновления списка процессов: {str(e)}", "SystemMonitor")

    def _update_disk_list(self):
        """Обновление списка дисков"""
        try:
            partitions = psutil.disk_partitions()
            self.disk_table.setRowCount(len(partitions))

            for row, partition in enumerate(partitions):
                try:
                    usage = psutil.disk_usage(partition.mountpoint)

                    # Устройство
                    device_item = QTableWidgetItem(partition.device)
                    device_item.setFlags(device_item.flags() & ~Qt.ItemIsEditable)
                    self.disk_table.setItem(row, 0, device_item)

                    # Точка монтирования
                    mount_item = QTableWidgetItem(partition.mountpoint)
                    mount_item.setFlags(mount_item.flags() & ~Qt.ItemIsEditable)
                    self.disk_table.setItem(row, 1, mount_item)

                    # Тип файловой системы
                    fstype_item = QTableWidgetItem(partition.fstype)
                    fstype_item.setFlags(fstype_item.flags() & ~Qt.ItemIsEditable)
                    self.disk_table.setItem(row, 2, fstype_item)

                    # Всего места
                    total_gb = usage.total / (1024 ** 3)
                    total_item = QTableWidgetItem(f"{total_gb:.1f} ГБ")
                    total_item.setFlags(total_item.flags() & ~Qt.ItemIsEditable)
                    self.disk_table.setItem(row, 3, total_item)

                    # Использовано
                    used_gb = usage.used / (1024 ** 3)
                    used_item = QTableWidgetItem(f"{used_gb:.1f} ГБ")
                    used_item.setFlags(used_item.flags() & ~Qt.ItemIsEditable)
                    self.disk_table.setItem(row, 4, used_item)

                    # Свободно
                    free_gb = usage.free / (1024 ** 3)
                    free_item = QTableWidgetItem(f"{free_gb:.1f} ГБ")
                    free_item.setFlags(free_item.flags() & ~Qt.ItemIsEditable)

                    # Цвет в зависимости от свободного места
                    if usage.percent > 90:
                        free_item.setForeground(QColor(255, 0, 0))
                    elif usage.percent > 80:
                        free_item.setForeground(QColor(255, 165, 0))

                    self.disk_table.setItem(row, 5, free_item)

                except Exception as e:
                    # Пропускаем недоступные разделы
                    continue

        except Exception as e:
            self.logger.error(f"Ошибка обновления списка дисков: {str(e)}", "SystemMonitor")

    def _update_network_list(self):
        """Обновление списка сетевых интерфейсов"""
        try:
            net_if_addrs = psutil.net_if_addrs()
            net_if_stats = psutil.net_if_stats()
            net_io_counters = psutil.net_io_counters(pernic=True)

            interfaces = list(net_if_addrs.keys())
            self.network_table.setRowCount(len(interfaces))

            for row, interface in enumerate(interfaces):
                # Имя интерфейса
                iface_item = QTableWidgetItem(interface)
                iface_item.setFlags(iface_item.flags() & ~Qt.ItemIsEditable)
                self.network_table.setItem(row, 0, iface_item)

                # IP адрес (берем первый IPv4 адрес)
                ip_address = "N/A"
                for addr in net_if_addrs.get(interface, []):
                    if addr.family == psutil.AF_INET:  # IPv4
                        ip_address = addr.address
                        break

                ip_item = QTableWidgetItem(ip_address)
                ip_item.setFlags(ip_item.flags() & ~Qt.ItemIsEditable)
                self.network_table.setItem(row, 1, ip_item)

                # Статус
                status = "Down"
                if interface in net_if_stats:
                    if net_if_stats[interface].isup:
                        status = "Up"

                status_item = QTableWidgetItem(status)
                status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)

                if status == "Up":
                    status_item.setForeground(QColor(0, 128, 0))
                else:
                    status_item.setForeground(QColor(255, 0, 0))

                self.network_table.setItem(row, 2, status_item)

                # Сетевая активность
                sent_mb = 0
                recv_mb = 0
                if interface in net_io_counters:
                    sent_mb = net_io_counters[interface].bytes_sent / (1024 ** 2)
                    recv_mb = net_io_counters[interface].bytes_recv / (1024 ** 2)

                sent_item = QTableWidgetItem(f"{sent_mb:.1f} МБ")
                sent_item.setFlags(sent_item.flags() & ~Qt.ItemIsEditable)
                self.network_table.setItem(row, 3, sent_item)

                recv_item = QTableWidgetItem(f"{recv_mb:.1f} МБ")
                recv_item.setFlags(recv_item.flags() & ~Qt.ItemIsEditable)
                self.network_table.setItem(row, 4, recv_item)

                # Ошибки
                errors = 0
                if interface in net_io_counters:
                    errors = net_io_counters[interface].errin + net_io_counters[interface].errout

                errors_item = QTableWidgetItem(str(errors))
                errors_item.setFlags(errors_item.flags() & ~Qt.ItemIsEditable)

                if errors > 0:
                    errors_item.setForeground(QColor(255, 0, 0))

                self.network_table.setItem(row, 5, errors_item)

        except Exception as e:
            self.logger.error(f"Ошибка обновления списка сети: {str(e)}", "SystemMonitor")

    def _update_services_list(self):
        """Обновление списка служб"""
        try:
            # Этот метод работает только на Windows
            if platform.system() != 'Windows':
                self.services_table.setRowCount(1)
                item = QTableWidgetItem("Только для Windows")
                self.services_table.setItem(0, 0, item)
                return

            # Используем WMI для получения списка служб
            import wmi
            c = wmi.WMI()

            services = []
            for service in c.Win32_Service():
                services.append({
                    'name': service.Name,
                    'display_name': service.DisplayName,
                    'state': service.State,
                    'start_mode': service.StartMode,
                    'path': service.PathName
                })

            # Ограничиваем количество служб
            services = services[:100]

            self.services_table.setRowCount(len(services))

            for row, service in enumerate(services):
                # Имя службы
                name_item = QTableWidgetItem(service['name'])
                name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
                self.services_table.setItem(row, 0, name_item)

                # Статус
                state_item = QTableWidgetItem(service['state'])
                state_item.setFlags(state_item.flags() & ~Qt.ItemIsEditable)

                if service['state'] == 'Running':
                    state_item.setForeground(QColor(0, 128, 0))
                elif service['state'] == 'Stopped':
                    state_item.setForeground(QColor(255, 0, 0))
                else:
                    state_item.setForeground(QColor(128, 128, 128))

                self.services_table.setItem(row, 1, state_item)

                # Тип запуска
                start_item = QTableWidgetItem(service['start_mode'])
                start_item.setFlags(start_item.flags() & ~Qt.ItemIsEditable)
                self.services_table.setItem(row, 2, start_item)

                # Путь
                path_item = QTableWidgetItem(service['path'] or 'N/A')
                path_item.setFlags(path_item.flags() & ~Qt.ItemIsEditable)
                self.services_table.setItem(row, 3, path_item)

        except ImportError:
            self.services_table.setRowCount(1)
            item = QTableWidgetItem("Установите wmi: pip install wmi")
            self.services_table.setItem(0, 0, item)
        except Exception as e:
            self.logger.error(f"Ошибка обновления списка служб: {str(e)}", "SystemMonitor")
            self.services_table.setRowCount(1)
            item = QTableWidgetItem(f"Ошибка: {str(e)}")
            self.services_table.setItem(0, 0, item)

    def _kill_process(self):
        """Завершение выбранного процесса"""
        selected_items = self.process_table.selectedItems()
        if not selected_items:
            return

        row = selected_items[0].row()
        pid_item = self.process_table.item(row, 0)
        name_item = self.process_table.item(row, 1)

        if pid_item and name_item:
            pid = int(pid_item.text())
            name = name_item.text()

            reply = QMessageBox.question(
                self, "Подтверждение завершения",
                f"Вы уверены, что хотите завершить процесс '{name}' (PID: {pid})?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                try:
                    process = psutil.Process(pid)
                    process.terminate()

                    self.logger.info(f"Завершен процесс: {name} (PID: {pid})", "SystemMonitor")
                    QMessageBox.information(self, "Завершено", f"Процесс '{name}' завершен")

                    # Обновляем список процессов
                    self._update_process_list()

                except psutil.NoSuchProcess:
                    QMessageBox.warning(self, "Ошибка", f"Процесс с PID {pid} не найден")
                except psutil.AccessDenied:
                    QMessageBox.critical(self, "Ошибка доступа", "Недостаточно прав для завершения процесса")
                except Exception as e:
                    self.logger.error(f"Ошибка завершения процесса: {str(e)}", "SystemMonitor")
                    QMessageBox.critical(self, "Ошибка", f"Не удалось завершить процесс:\n{str(e)}")

    def _show_detailed_info(self):
        """Показать подробную информацию"""
        # Здесь можно добавить дополнительные детали
        QMessageBox.information(self, "Подробная информация",
                              "Детальная информация доступна на соответствующих вкладках")

    def refresh_stats(self):
        """Публичный метод для обновления статистики"""
        self._update_system_info()