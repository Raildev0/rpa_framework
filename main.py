# main.py
#!/usr/bin/env python3
"""
Главная точка входа RPA Framework
Запускает PyQt6 GUI интерфейс
"""

import sys
import os

# Добавляем корень проекта в PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Запуск GUI приложения"""
    try:
        # Импортируем напрямую из создаваемого файла
        from presentation.gui.main_window import main as gui_main
        gui_main()
    except ImportError as e:
        print(f"Ошибка импорта: {e}")
        print("Проверьте структуру папок:")
        print("  mkdir -p presentation/gui/widgets")
        print("  touch presentation/__init__.py")
        print("  touch presentation/gui/__init__.py")
        print("\nУстановите зависимости:")
        print("  pip install -r requirements-gui.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()