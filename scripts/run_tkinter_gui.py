#!/usr/bin/env python3
"""
Скрипт запуска Tkinter GUI
"""

import sys
import os
from pathlib import Path

# Добавляем путь к проекту
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

if __name__ == "__main__":
    try:
        from presentation.tkinter_gui import main
        sys.exit(main())
    except ImportError as e:
        print(f"Ошибка импорта: {e}")
        print("Убедитесь, что все зависимости установлены")
        print("pip install psutil PyYAML")
        sys.exit(1)