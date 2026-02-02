"""
Модуль аудит-логирования действий пользователя
"""

import json
import csv
from datetime import datetime
from pathlib import Path
from enum import Enum
from functools import wraps


class ActionType(Enum):
    """Типы действий для логирования"""
    LOGIN = "login"
    LOGOUT = "logout"
    BUTTON_CLICK = "button_click"
    TAB_CHANGE = "tab_change"
    MENU_ACTION = "menu_action"
    WORKFLOW_RUN = "workflow_run"
    WORKFLOW_STOP = "workflow_stop"
    WORKFLOW_CREATE = "workflow_create"
    WORKFLOW_EDIT = "workflow_edit"
    WORKFLOW_DELETE = "workflow_delete"
    CONFIG_LOAD = "config_load"
    CONFIG_SAVE = "config_save"
    CONFIG_CHANGE = "config_change"
    ERROR = "error"
    INFO = "info"
    WARNING = "warning"


class AuditLogger:
    """Класс для аудит-логирования"""

    def __init__(self, log_dir="var/logs"):
        self.log_dir = Path(log_dir)
        self._ensure_log_dir()

        # Пути к файлам логов
        self.audit_log_path = self.log_dir / "audit.log"
        self.csv_log_path = self.log_dir / "audit.csv"

        # Инициализируем CSV файл, если он не существует
        self._init_csv_log()

    def _ensure_log_dir(self):
        """Создание директории для логов, если не существует"""
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def _init_csv_log(self):
        """Инициализация CSV файла с заголовками"""
        if not self.csv_log_path.exists():
            with open(self.csv_log_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, delimiter=';')
                writer.writerow([
                    'timestamp', 'action_type', 'module', 'user',
                    'details', 'session_id', 'success'
                ])

    def log_action(self, action_type, module="", user="unknown",
                   details="", session_id="", success=True):
        """
        Логирование действия пользователя

        Args:
            action_type (str или ActionType): Тип действия
            module (str): Модуль/компонент системы
            user (str): Идентификатор пользователя
            details (str): Детали действия
            session_id (str): ID сессии
            success (bool): Успешно ли выполнено действие
        """
        try:
            # Преобразуем ActionType в строку, если это enum
            if isinstance(action_type, ActionType):
                action_str = action_type.value
            else:
                action_str = str(action_type)

            timestamp = datetime.now().isoformat()

            # Создаем запись лога
            log_entry = {
                'timestamp': timestamp,
                'action_type': action_str,
                'module': module,
                'user': user,
                'details': details,
                'session_id': session_id,
                'success': success
            }

            # Записываем в JSON лог
            self._write_json_log(log_entry)

            # Записываем в CSV лог
            self._write_csv_log(log_entry)

            # Также выводим в консоль для отладки
            print(f"[AUDIT] {timestamp} [{action_str}] {module}: {details}")

        except Exception as e:
            print(f"Ошибка аудит-логирования: {str(e)}")

    def _write_json_log(self, log_entry):
        """Запись в JSON лог"""
        try:
            # Формируем строку JSON
            log_line = json.dumps(log_entry, ensure_ascii=False)

            # Записываем в файл
            with open(self.audit_log_path, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')

        except Exception as e:
            print(f"Ошибка записи JSON лога: {str(e)}")

    def _write_csv_log(self, log_entry):
        """Запись в CSV лог"""
        try:
            with open(self.csv_log_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f, delimiter=';')
                writer.writerow([
                    log_entry['timestamp'],
                    log_entry['action_type'],
                    log_entry['module'],
                    log_entry['user'],
                    log_entry['details'],
                    log_entry['session_id'],
                    'YES' if log_entry['success'] else 'NO'
                ])

        except Exception as e:
            print(f"Ошибка записи CSV лога: {str(e)}")

    def get_recent_logs(self, limit=100):
        """Получение последних записей логов"""
        try:
            logs = []
            if self.audit_log_path.exists():
                with open(self.audit_log_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    # Берем последние limit строк
                    for line in lines[-limit:]:
                        try:
                            log_entry = json.loads(line.strip())
                            logs.append(log_entry)
                        except json.JSONDecodeError:
                            continue

            return logs

        except Exception as e:
            print(f"Ошибка чтения логов: {str(e)}")
            return []

    def search_logs(self, search_term, field=None):
        """Поиск по логам"""
        try:
            results = []
            if self.audit_log_path.exists():
                with open(self.audit_log_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            log_entry = json.loads(line.strip())

                            # Поиск по всем полям или конкретному полю
                            if field and field in log_entry:
                                if search_term.lower() in str(log_entry[field]).lower():
                                    results.append(log_entry)
                            else:
                                # Поиск по всем полям
                                for value in log_entry.values():
                                    if search_term.lower() in str(value).lower():
                                        results.append(log_entry)
                                        break

                        except json.JSONDecodeError:
                            continue

            return results

        except Exception as e:
            print(f"Ошибка поиска по логам: {str(e)}")
            return []

    def export_logs(self, output_format='json', output_path=None):
        """Экспорт логов"""
        try:
            logs = self.get_recent_logs(1000)

            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = self.log_dir / f"audit_export_{timestamp}.{output_format}"

            if output_format == 'json':
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(logs, f, indent=2, ensure_ascii=False)

            elif output_format == 'csv':
                with open(output_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f, delimiter=';')
                    writer.writerow([
                        'timestamp', 'action_type', 'module', 'user',
                        'details', 'session_id', 'success'
                    ])
                    for log in logs:
                        writer.writerow([
                            log['timestamp'],
                            log['action_type'],
                            log['module'],
                            log['user'],
                            log['details'],
                            log['session_id'],
                            'YES' if log['success'] else 'NO'
                        ])

            return str(output_path)

        except Exception as e:
            print(f"Ошибка экспорта логов: {str(e)}")
            return None


def log_action(action_type=None, module=""):
    """
    Декоратор для логирования действий функции

    Args:
        action_type (ActionType): Тип действия
        module (str): Название модуля
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Пытаемся определить self из аргументов
            instance = args[0] if args else None

            try:
                # Выполняем функцию
                result = func(*args, **kwargs)

                # Логируем успешное выполнение
                if audit_logger and action_type:
                    details = f"Выполнена функция: {func.__name__}"
                    if instance:
                        details += f" из {instance.__class__.__name__}"

                    # Пытаемся получить session_id из instance
                    session_id = getattr(instance, 'session_id', '') if instance else ''

                    audit_logger.log_action(
                        action_type=action_type,
                        module=module or func.__module__,
                        details=details,
                        session_id=session_id,
                        success=True
                    )

                return result

            except Exception as e:
                # Логируем ошибку
                if audit_logger:
                    details = f"Ошибка в функции {func.__name__}: {str(e)}"
                    session_id = getattr(instance, 'session_id', '') if instance else ''

                    audit_logger.log_action(
                        action_type=ActionType.ERROR,
                        module=module or func.__module__,
                        details=details,
                        session_id=session_id,
                        success=False
                    )

                # Пробрасываем исключение дальше
                raise

        return wrapper
    return decorator


# Глобальный экземпляр логгера
audit_logger = AuditLogger()

# Экспорт типов действий и декоратора
__all__ = ['AuditLogger', 'ActionType', 'log_action', 'audit_logger']