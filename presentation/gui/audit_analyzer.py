"""
Утилиты для анализа аудит-логов
"""

import json
import csv
from datetime import datetime, timedelta
from collections import Counter
from pathlib import Path


class AuditAnalyzer:
    """Анализатор аудит-логов"""

    def __init__(self, log_dir="var/logs/audit"):
        self.log_dir = Path(log_dir)

    def load_logs(self, days_back=7):
        """Загрузка логов за указанный период"""
        logs = []
        cutoff_date = datetime.now() - timedelta(days=days_back)

        # Загружаем из JSON
        json_file = self.log_dir / "audit.json"
        if json_file.exists():
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    all_logs = json.load(f)

                for log in all_logs:
                    try:
                        log_date = datetime.fromisoformat(log['timestamp'])
                        if log_date >= cutoff_date:
                            logs.append(log)
                    except:
                        logs.append(log)
            except json.JSONDecodeError:
                pass

        return logs

    def get_user_activity_report(self, days_back=7):
        """Отчет по активности пользователей"""
        logs = self.load_logs(days_back)

        report = {
            'total_actions': len(logs),
            'unique_users': set(),
            'actions_by_user': Counter(),
            'actions_by_type': Counter(),
            'actions_by_hour': Counter(),
            'peak_hours': [],
            'most_active_user': None,
            'most_common_action': None
        }

        for log in logs:
            # Пользователи
            user = log.get('user', 'system')
            report['unique_users'].add(user)
            report['actions_by_user'][user] += 1

            # Типы действий
            action_type = log.get('action_type', 'unknown')
            report['actions_by_type'][action_type] += 1

            # Часы активности
            try:
                hour = datetime.fromisoformat(log['timestamp']).hour
                report['actions_by_hour'][hour] += 1
            except:
                pass

        # Анализ
        if report['actions_by_user']:
            report['most_active_user'] = report['actions_by_user'].most_common(1)[0]

        if report['actions_by_type']:
            report['most_common_action'] = report['actions_by_type'].most_common(1)[0]

        # Пиковые часы (топ 3)
        report['peak_hours'] = report['actions_by_hour'].most_common(3)

        return report

    def get_session_report(self, session_id):
        """Отчет по конкретной сессии"""
        logs = self.load_logs(days_back=30)
        session_logs = [log for log in logs if log.get('session_id') == session_id]

        if not session_logs:
            return None

        # Находим начало и конец сессии
        start_time = min(datetime.fromisoformat(log['timestamp']) for log in session_logs)
        end_time = max(datetime.fromisoformat(log['timestamp']) for log in session_logs)
        duration = end_time - start_time

        # Анализируем действия
        actions_by_type = Counter()
        actions_by_module = Counter()

        for log in session_logs:
            actions_by_type[log.get('action_type', 'unknown')] += 1
            actions_by_module[log.get('module', 'unknown')] += 1

        report = {
            'session_id': session_id,
            'start_time': start_time,
            'end_time': end_time,
            'duration_seconds': duration.total_seconds(),
            'total_actions': len(session_logs),
            'actions_by_type': dict(actions_by_type),
            'actions_by_module': dict(actions_by_module),
            'user': session_logs[0].get('user', 'system') if session_logs else 'unknown',
            'ip_address': session_logs[0].get('ip_address', 'unknown') if session_logs else 'unknown'
        }

        return report

    def export_report(self, report_type='daily', output_format='json'):
        """Экспорт отчета"""
        if report_type == 'daily':
            report = self.get_user_activity_report(days_back=1)
        elif report_type == 'weekly':
            report = self.get_user_activity_report(days_back=7)
        elif report_type == 'monthly':
            report = self.get_user_activity_report(days_back=30)
        else:
            report = self.get_user_activity_report(days_back=7)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = self.log_dir / 'reports'
        output_dir.mkdir(exist_ok=True)

        if output_format == 'json':
            output_file = output_dir / f'report_{report_type}_{timestamp}.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2, default=str)

        elif output_format == 'csv':
            output_file = output_dir / f'report_{report_type}_{timestamp}.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # Основная информация
                writer.writerow(['Параметр', 'Значение'])
                writer.writerow(['Тип отчета', report_type])
                writer.writerow(['Период', f'{report_type}'])
                writer.writerow(['Всего действий', report['total_actions']])
                writer.writerow(['Уникальных пользователей', len(report['unique_users'])])

                writer.writerow([])
                writer.writerow(['Действия по пользователям'])
                writer.writerow(['Пользователь', 'Количество действий'])
                for user, count in report['actions_by_user'].most_common():
                    writer.writerow([user, count])

                writer.writerow([])
                writer.writerow(['Действия по типам'])
                writer.writerow(['Тип действия', 'Количество'])
                for action_type, count in report['actions_by_type'].most_common():
                    writer.writerow([action_type, count])

        return output_file

    def cleanup_old_logs(self, days_to_keep=30):
        """Очистка старых логов"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        # Очищаем JSON логи
        json_file = self.log_dir / "audit.json"
        if json_file.exists():
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)

                # Фильтруем старые логи
                filtered_logs = []
                for log in logs:
                    try:
                        log_date = datetime.fromisoformat(log['timestamp'])
                        if log_date >= cutoff_date:
                            filtered_logs.append(log)
                    except:
                        filtered_logs.append(log)  # Оставляем если не можем распарсить

                # Сохраняем обратно
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(filtered_logs, f, ensure_ascii=False, indent=2)

                print(f"Очищены логи старше {days_to_keep} дней. Осталось записей: {len(filtered_logs)}")

            except json.JSONDecodeError:
                print("Ошибка при чтении JSON логов")

        # Очищаем CSV логи (создаем новый файл)
        csv_file = self.log_dir / "audit.csv"
        if csv_file.exists():
            try:
                with open(csv_file, 'r', newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)

                # Фильтруем
                filtered_rows = []
                for row in rows:
                    try:
                        log_date = datetime.fromisoformat(row['timestamp'])
                        if log_date >= cutoff_date:
                            filtered_rows.append(row)
                    except:
                        filtered_rows.append(row)

                # Сохраняем обратно
                with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=reader.fieldnames)
                    writer.writeheader()
                    writer.writerows(filtered_rows)

            except Exception as e:
                print(f"Ошибка при обработке CSV: {e}")