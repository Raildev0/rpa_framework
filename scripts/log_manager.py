#!/usr/bin/env python3
"""
Утилита управления логами RPA Framework
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import argparse
import json
import shutil


class LogManager:
    """Менеджер логов RPA Framework"""

    def __init__(self, logs_base_dir: str = "./var/logs"):
        self.logs_base_dir = Path(logs_base_dir)
        self.sessions_dir = self.logs_base_dir / "sessions"
        self.archive_dir = self.logs_base_dir / "archive"

        # Создаем директории если не существуют
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(parents=True, exist_ok=True)

    def list_sessions(self, show_details: bool = False):
        """Список сессионных логов"""
        session_logs = list(self.sessions_dir.glob("Log_*.txt"))
        session_logs.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        print(f"\nСессионные логи ({len(session_logs)}):")
        print("=" * 100)

        for i, log_file in enumerate(session_logs, 1):
            stat = log_file.stat()
            size_kb = stat.st_size / 1024
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%d-%m-%Y %H:%M:%S")

            print(f"{i:3d}. {log_file.name}")
            print(f"     Размер: {size_kb:.1f} KB")
            print(f"     Изменен: {modified}")
            print(f"     Путь: {log_file}")

            if show_details:
                # Показываем первые 3 строки из файла
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()[:3]
                        print(f"     Начало файла:")
                        for line in lines:
                            print(f"       {line.strip()}")
                except:
                    print(f"     Не удалось прочитать файл")
            print()

    def list_archive(self):
        """Список архивных логов"""
        archive_logs = list(self.archive_dir.glob("Log_*.txt"))
        archive_logs.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        print(f"\nАрхивные логи ({len(archive_logs)}):")
        print("=" * 100)

        for i, log_file in enumerate(archive_logs[:20], 1):  # Показываем первые 20
            stat = log_file.stat()
            size_kb = stat.st_size / 1024
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%d-%m-%Y %H:%M:%S")

            print(f"{i:3d}. {log_file.name}")
            print(f"     Размер: {size_kb:.1f} KB")
            print(f"     Изменен: {modified}")
            print(f"     Путь: {log_file}")
            print()

    def view_log(self, log_number: int = None, log_file: str = None, tail_lines: int = None):
        """Просмотр лога"""
        if log_file:
            log_path = Path(log_file)
        elif log_number:
            session_logs = list(self.sessions_dir.glob("Log_*.txt"))
            session_logs.sort(key=lambda x: x.stat().st_mtime, reverse=True)

            if 1 <= log_number <= len(session_logs):
                log_path = session_logs[log_number - 1]
            else:
                print(f"Неверный номер лога. Доступно: 1-{len(session_logs)}")
                return
        else:
            print("Укажите номер лога или путь к файлу")
            return

        if not log_path.exists():
            print(f"Файл не найден: {log_path}")
            return

        print(f"\nПросмотр лога: {log_path.name}")
        print("=" * 100)

        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                if tail_lines:
                    lines = f.readlines()
                    start_line = max(0, len(lines) - tail_lines)
                    content = ''.join(lines[start_line:])
                else:
                    content = f.read()

            print(content)
            print("=" * 100)

            # Статистика
            lines_count = len(content.splitlines())
            file_size = log_path.stat().st_size
            print(f"Всего строк: {lines_count}")
            print(f"Размер файла: {file_size:,} байт ({file_size / 1024:.1f} KB)")

        except Exception as e:
            print(f"Ошибка чтения файла: {str(e)}")

    def search_logs(self, search_term: str, limit: int = 10):
        """Поиск в логах"""
        # Ищем в сессионных логах
        session_logs = list(self.sessions_dir.glob("Log_*.txt"))
        session_logs.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        print(f"\nПоиск '{search_term}' в логах:")
        print("=" * 100)

        found_in_files = 0

        for log_file in session_logs[:limit]:
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                    if search_term.lower() in content.lower():
                        lines = content.splitlines()
                        matches = [line for line in lines if search_term.lower() in line.lower()]

                        print(f"\nНайдено в файле: {log_file.name}")
                        print(f"Количество совпадений: {len(matches)}")

                        for match in matches[:3]:  # Показываем первые 3 совпадения
                            print(f"  - {match}")

                        if len(matches) > 3:
                            print(f"  ... и еще {len(matches) - 3} совпадений")

                        found_in_files += 1

            except Exception as e:
                print(f"Ошибка чтения файла {log_file.name}: {str(e)}")

        if found_in_files == 0:
            print("Совпадений не найдено")

    def cleanup_logs(self, keep_last: int = 10, move_to_archive: bool = True):
        """Очистка старых логов"""
        session_logs = list(self.sessions_dir.glob("Log_*.txt"))
        session_logs.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        if len(session_logs) <= keep_last:
            print(f"Логов всего {len(session_logs)}, меньше или равно {keep_last}. Очистка не требуется.")
            return

        logs_to_cleanup = session_logs[keep_last:]

        print(f"\nОчистка логов. Сохраняем последние {keep_last}, удаляем {len(logs_to_cleanup)}...")

        cleaned_count = 0
        archived_count = 0

        for log_file in logs_to_cleanup:
            try:
                if move_to_archive:
                    # Перемещаем в архив
                    archive_path = self.archive_dir / log_file.name
                    shutil.move(str(log_file), str(archive_path))
                    archived_count += 1
                    print(f"  Архивирован: {log_file.name}")
                else:
                    # Удаляем
                    log_file.unlink()
                    cleaned_count += 1
                    print(f"  Удален: {log_file.name}")

            except Exception as e:
                print(f"  Ошибка обработки {log_file.name}: {str(e)}")

        if move_to_archive:
            print(f"\nЗавершено. Архивировано {archived_count} логов.")
        else:
            print(f"\nЗавершено. Удалено {cleaned_count} логов.")

    def get_statistics(self):
        """Статистика по логам"""
        session_logs = list(self.sessions_dir.glob("Log_*.txt"))
        archive_logs = list(self.archive_dir.glob("Log_*.txt"))

        # Подсчет общего размера
        total_size_sessions = sum(f.stat().st_size for f in session_logs)
        total_size_archive = sum(f.stat().st_size for f in archive_logs)

        # Самый старый и новый лог
        if session_logs:
            session_logs.sort(key=lambda x: x.stat().st_mtime)
            oldest_session = session_logs[0].name
            newest_session = session_logs[-1].name
        else:
            oldest_session = newest_session = "Нет логов"

        print(f"\nСтатистика логов RPA Framework:")
        print("=" * 60)
        print(f"Сессионные логи: {len(session_logs)} файлов")
        print(f"  Общий размер: {total_size_sessions / 1024 / 1024:.2f} MB")
        print(f"  Самый старый: {oldest_session}")
        print(f"  Самый новый:  {newest_session}")
        print(f"\nАрхивные логи: {len(archive_logs)} файлов")
        print(f"  Общий размер: {total_size_archive / 1024 / 1024:.2f} MB")
        print(f"\nВсего: {len(session_logs) + len(archive_logs)} файлов")
        print(f"       {(total_size_sessions + total_size_archive) / 1024 / 1024:.2f} MB")
        print("=" * 60)


def main():
    """Точка входа"""
    parser = argparse.ArgumentParser(description='Менеджер логов RPA Framework')
    parser.add_argument('--list', '-l', action='store_true', help='Список сессионных логов')
    parser.add_argument('--list-archive', '-la', action='store_true', help='Список архивных логов')
    parser.add_argument('--details', '-d', action='store_true', help='Показать детали при листинге')
    parser.add_argument('--view', '-v', type=int, help='Просмотреть лог по номеру')
    parser.add_argument('--file', '-f', help='Просмотреть указанный лог файл')
    parser.add_argument('--tail', '-t', type=int, help='Показать последние N строк лога')
    parser.add_argument('--search', '-s', help='Поиск термина в логах')
    parser.add_argument('--cleanup', '-c', type=int, help='Очистить старые логи, оставить последние N')
    parser.add_argument('--cleanup-delete', '-cd', type=int, help='Удалить старые логи (без архивации)')
    parser.add_argument('--stats', action='store_true', help='Статистика по логам')
    parser.add_argument('--dir', default='./var/logs', help='Базовая директория логов')

    args = parser.parse_args()

    log_manager = LogManager(args.dir)

    if args.list:
        log_manager.list_sessions(args.details)

    elif args.list_archive:
        log_manager.list_archive()

    elif args.view:
        log_manager.view_log(args.view, tail_lines=args.tail)

    elif args.file:
        log_manager.view_log(log_file=args.file, tail_lines=args.tail)

    elif args.search:
        log_manager.search_logs(args.search)

    elif args.cleanup:
        log_manager.cleanup_logs(args.cleanup, move_to_archive=True)

    elif args.cleanup_delete:
        log_manager.cleanup_logs(args.cleanup_delete, move_to_archive=False)

    elif args.stats:
        log_manager.get_statistics()

    else:
        # По умолчанию показываем список сессионных логов
        log_manager.list_sessions()


if __name__ == "__main__":
    main()