"""
Планировщик задач для аудит-системы
"""

import schedule
import time
import threading
from datetime import datetime
from pathlib import Path


class AuditScheduler:
    """Планировщик автоматических задач для аудит-системы"""

    def __init__(self, logger):
        self.logger = logger
        self.running = False
        self.thread = None

        # Инициализируем анализатор
        from .audit_analyzer import AuditAnalyzer
        self.analyzer = AuditAnalyzer()

        # Инициализируем логгер
        from .audit_logger import audit_logger

        self.audit_logger = audit_logger

    def start(self):
        """Запуск планировщика"""
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()

        self.audit_logger.log_action(
            action_type="scheduler_start",
            module="AuditScheduler",
            details="Запущен планировщик аудит-задач"
        )

        self.logger.info("Планировщик аудит-задач запущен", "AuditScheduler")

    def stop(self):
        """Остановка планировщика"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)

        self.audit_logger.log_action(
            action_type="scheduler_stop",
            module="AuditScheduler",
            details="Остановлен планировщик аудит-задач"
        )

        self.logger.info("Планировщик аудит-задач остановлен", "AuditScheduler")

    def _run_scheduler(self):
        """Запуск планировщика в отдельном потоке"""
        # Ежедневная очистка старых логов (в 2:00 ночи)
        schedule.every().day.at("02:00").do(self._cleanup_old_logs)

        # Ежедневный отчет (в 23:59)
        schedule.every().day.at("23:59").do(self._generate_daily_report)

        # Еженедельный отчет (в воскресенье в 23:59)
        schedule.every().sunday.at("23:59").do(self._generate_weekly_report)

        # Ежемесячный отчет (в последний день месяца в 23:59)
        schedule.every().month.at("23:59").do(self._generate_monthly_report)

        # Проверка размера логов каждый час
        schedule.every().hour.do(self._check_log_size)

        self.logger.info("Задачи планировщика настроены", "AuditScheduler")

        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Проверяем каждую минуту

    def _cleanup_old_logs(self):
        """Очистка старых логов"""
        try:
            self.analyzer.cleanup_old_logs(days_to_keep=90)  # Храним 90 дней

            self.audit_logger.log_action(
                action_type="cleanup",
                module="AuditScheduler",
                details="Автоматическая очистка старых логов"
            )

            self.logger.info("Автоматическая очистка логов выполнена", "AuditScheduler")
        except Exception as e:
            self.logger.error(f"Ошибка очистки логов: {str(e)}", "AuditScheduler")

    def _generate_daily_report(self):
        """Генерация ежедневного отчета"""
        try:
            report_file = self.analyzer.export_report('daily', 'json')

            self.audit_logger.log_action(
                action_type="report_generate",
                module="AuditScheduler",
                details=f"Сгенерирован ежедневный отчет: {report_file.name}"
            )

            self.logger.info(f"Ежедневный отчет сгенерирован: {report_file}", "AuditScheduler")
        except Exception as e:
            self.logger.error(f"Ошибка генерации отчета: {str(e)}", "AuditScheduler")

    def _generate_weekly_report(self):
        """Генерация еженедельного отчета"""
        try:
            report_file = self.analyzer.export_report('weekly', 'json')

            self.audit_logger.log_action(
                action_type="report_generate",
                module="AuditScheduler",
                details=f"Сгенерирован еженедельный отчет: {report_file.name}"
            )

            self.logger.info(f"Еженедельный отчет сгенерирован: {report_file}", "AuditScheduler")
        except Exception as e:
            self.logger.error(f"Ошибка генерации отчета: {str(e)}", "AuditScheduler")

    def _generate_monthly_report(self):
        """Генерация ежемесячного отчета"""
        try:
            report_file = self.analyzer.export_report('monthly', 'json')

            self.audit_logger.log_action(
                action_type="report_generate",
                module="AuditScheduler",
                details=f"Сгенерирован ежемесячный отчет: {report_file.name}"
            )

            self.logger.info(f"Ежемесячный отчет сгенерирован: {report_file}", "AuditScheduler")
        except Exception as e:
            self.logger.error(f"Ошибка генерации отчета: {str(e)}", "AuditScheduler")

    def _check_log_size(self):
        """Проверка размера логов"""
        try:
            log_dir = Path("var/logs/audit")
            if not log_dir.exists():
                return

            total_size = sum(f.stat().st_size for f in log_dir.rglob('*') if f.is_file())
            size_mb = total_size / (1024 * 1024)

            if size_mb > 100:  # Предупреждение если больше 100 MB
                self.audit_logger.log_action(
                    action_type="warning",
                    module="AuditScheduler",
                    details=f"Размер логов превышает 100 MB: {size_mb:.2f} MB"
                )

                self.logger.warning(f"Размер логов превышает 100 MB: {size_mb:.2f} MB", "AuditScheduler")

        except Exception as e:
            self.logger.error(f"Ошибка проверки размера логов: {str(e)}", "AuditScheduler")