#!/usr/bin/env python3
"""
Утилита для просмотра логов RPA Framework
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import argparse


def list_logs(logs_dir: str = "./var/logs/sessions"):
    """Список доступных лог файлов"""
    logs_path = Path(logs_dir)

    if not logs_path.exists():
        print(f"Директория логов не найдена: {logs_dir}")
        return []

    log_files = sorted(logs_path.glob("Log_*.txt"), reverse=True)

    print(f"\nДоступные лог файлы ({len(log_files)}):")
    print("=" * 80)

    for i, log_file in enumerate(log_files, 1):
        file_size = log_file.stat().st_size
        file_date = log_file.stem.replace("Log_", "").replace("_", " ").replace("-", ":")

        print(f"{i:3d}. {log_file.name}")
        print(f"     Дата: {file_date}")
        print(f"     Размер: {file_size:,} байт")
        print(f"     Путь: {log_file}")
        print()

    return log_files


def view_log(log_file: Path, tail_lines: int = None):
    """Просмотр лог файла"""
    if not log_file.exists():
        print(f"Файл не найден: {log_file}")
        return

    print(f"\nПросмотр лог файла: {log_file.name}")
    print("=" * 80)

    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            if tail_lines:
                lines = f.readlines()
                start_line = max(0, len(lines) - tail_lines)
                content = ''.join(lines[start_line:])
            else:
                content = f.read()

        print(content)
        print("=" * 80)
        print(f"Всего строк: {len(content.splitlines())}")

    except Exception as e:
        print(f"Ошибка чтения файла: {str(e)}")


def search_in_logs(search_term: str, logs_dir: str = "./var/logs/sessions"):
    """Поиск термина в логах"""
    logs_path = Path(logs_dir)

    if not logs_path.exists():
        print(f"Директория логов не найдена: {logs_dir}")
        return

    log_files = sorted(logs_path.glob("Log_*.txt"), reverse=True)

    print(f"\nПоиск '{search_term}' в логах:")
    print("=" * 80)

    for log_file in log_files[:10]:  # Ищем в последних 10 файлах
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                content = f.read()

                if search_term.lower() in content.lower():
                    lines = content.splitlines()
                    matches = [line for line in lines if search_term.lower() in line.lower()]

                    print(f"\nНайдено в файле: {log_file.name}")
                    print(f"Количество совпадений: {len(matches)}")

                    for match in matches[:5]:  # Показываем первые 5 совпадений
                        print(f"  - {match}")

                    if len(matches) > 5:
                        print(f"  ... и еще {len(matches) - 5} совпадений")

        except Exception as e:
            print(f"Ошибка чтения файла {log_file.name}: {str(e)}")


def main():
    """Точка входа"""
    parser = argparse.ArgumentParser(description='Утилита просмотра логов RPA Framework')
    parser.add_argument('--list', '-l', action='store_true', help='Список доступных лог файлов')
    parser.add_argument('--view', '-v', type=int, help='Просмотреть лог файл по номеру')
    parser.add_argument('--file', '-f', help='Просмотреть указанный лог файл')
    parser.add_argument('--tail', '-t', type=int, help='Показать последние N строк лога')
    parser.add_argument('--search', '-s', help='Поиск термина в логах')
    parser.add_argument('--dir', '-d', default='./var/logs/sessions', help='Директория с логами')

    args = parser.parse_args()

    # Устанавливаем директорию логов
    logs_dir = args.dir

    if args.list:
        list_logs(logs_dir)

    elif args.view:
        log_files = list_logs(logs_dir)
        if 0 < args.view <= len(log_files):
            view_log(log_files[args.view - 1], args.tail)
        else:
            print(f"Неверный номер лог файла. Доступно: 1-{len(log_files)}")

    elif args.file:
        view_log(Path(args.file), args.tail)

    elif args.search:
        search_in_logs(args.search, logs_dir)

    else:
        # По умолчанию показываем список
        list_logs(logs_dir)


if __name__ == "__main__":
    main()