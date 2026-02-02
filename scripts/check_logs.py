#!/usr/bin/env python3
"""
Проверка создания лог файлов
"""

import os
import sys
from pathlib import Path
from datetime import datetime


def check_logs():
    """Проверка наличия лог файлов"""
    print("Проверка лог файлов RPA Framework...")
    print("=" * 60)

    # Проверяем основные директории
    base_dirs = [
        './var/logs',
        './var/logs/sessions',
        './var/logs/archive',
        './var/outputs'
    ]

    for dir_path in base_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✅ {dir_path}")
        else:
            print(f"❌ {dir_path} (отсутствует)")

    print("\nФайлы в sessions/:")
    sessions_dir = Path('./var/logs/sessions')
    if sessions_dir.exists():
        log_files = list(sessions_dir.glob("Log_*.txt"))
        if log_files:
            for log_file in sorted(log_files, key=lambda x: x.stat().st_mtime, reverse=True)[:5]:
                size = log_file.stat().st_size
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                print(f"  📄 {log_file.name} ({size:,} байт, {mtime:%H:%M:%S})")
        else:
            print("  ⚠️  Лог файлы не найдены")
    else:
        print("  ❌ Директория sessions/ не существует")

    print("\nФайлы в archive/:")
    archive_dir = Path('./var/logs/archive')
    if archive_dir.exists():
        archive_files = list(archive_dir.glob("Log_*.txt"))
        if archive_files:
            print(f"  📚 {len(archive_files)} архивных файлов")
        else:
            print("  📭 Архив пуст")
    else:
        print("  📭 Архив не существует")

    print("\nИнструкция:")
    print("1. python main.py --profile development   # Консоль + файл")
    print("2. python main.py --profile production    # Только файл (проверьте sessions/)")
    print("3. python scripts/check_logs.py           # Проверить файлы")
    print("=" * 60)


def main():
    """Точка входа"""
    check_logs()


if __name__ == "__main__":
    main()