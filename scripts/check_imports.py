#!/usr/bin/env python3
"""
Скрипт проверки импортов во всех файлах GUI
"""

import os
import ast
from pathlib import Path


def check_file_imports(filepath):
    """Проверка импортов в файле"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    try:
        tree = ast.parse(content)
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for name in node.names:
                    imports.append(name.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for name in node.names:
                    imports.append(f"{module}.{name.name}")

        return imports
    except SyntaxError as e:
        print(f"Syntax error in {filepath}: {e}")
        return []


def find_missing_imports(imports):
    """Поиск отсутствующих импортов"""
    missing = []
    for imp in imports:
        try:
            if '.' in imp:
                module_name = imp.split('.')[0]
            else:
                module_name = imp

            # Игнорируем локальные импорты и стандартные библиотеки
            if module_name in ['PyQt5', 'PyQtChart', 'yaml', 'psutil']:
                try:
                    __import__(module_name)
                except ImportError:
                    missing.append(module_name)
        except Exception:
            pass

    return missing


def fix_common_imports(filepath):
    """Автоматическое исправление общих проблем с импортами"""
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    fixed_lines = []
    changes_made = False

    for line in lines:
        # Проверяем, есть ли импорт QSplitter
        if 'QSplitter' in line and 'from PyQt5.QtWidgets import' in line:
            # Убедимся, что QSplitter в списке импортов
            if 'QSplitter' not in line:
                # Добавляем QSplitter в импорт
                line = line.replace('from PyQt5.QtWidgets import (',
                                    'from PyQt5.QtWidgets import (QSplitter, ')
                changes_made = True

        # Проверяем другие общие импорты
        if 'QChart' in line and 'PyQt5.QtChart' not in line:
            if 'from PyQt5.QtChart import' not in line:
                # Добавляем импорт PyQtChart
                fixed_lines.append('from PyQt5.QtChart import QChart, QChartView, QLineSeries, QValueAxis\n')
                changes_made = True

        fixed_lines.append(line)

    if changes_made:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(fixed_lines)
        print(f"✓ Fixed imports in {filepath}")

    return changes_made


def main():
    """Основная функция"""
    print("=" * 60)
    print("Проверка импортов GUI")
    print("=" * 60)

    gui_dir = Path('../presentation/gui')

    if not gui_dir.exists():
        print(f"❌ Directory not found: {gui_dir}")
        return

    files_to_check = [
        gui_dir / 'main_window.py',
        gui_dir / 'widgets' / 'log_viewer.py',
        gui_dir / 'widgets' / 'config_editor.py',
        gui_dir / 'widgets' / 'workflow_manager.py',
        gui_dir / 'widgets' / 'system_monitor.py',
    ]

    for filepath in files_to_check:
        if filepath.exists():
            print(f"\n🔍 Checking {filepath.name}...")

            # Проверяем импорты
            imports = check_file_imports(filepath)
            missing = find_missing_imports(imports)

            if missing:
                print(f"  ❌ Missing imports: {', '.join(missing)}")
            else:
                print(f"  ✅ All imports found")

            # Пробуем автоматически исправить
            if fix_common_imports(filepath):
                print(f"  🔧 Auto-fixed some imports")

        else:
            print(f"\n❌ File not found: {filepath}")

    print("\n" + "=" * 60)
    print("Рекомендуемые импорты для виджетов:")
    print("=" * 60)

    print("\n📌 Для main_window.py:")
    print("""from PyQt5.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout,
                            QHBoxLayout, QPushButton, QLabel, QStatusBar,
                            QMessageBox, QApplication, QMenuBar, QMenu,
                            QAction, QFileDialog, QSystemTrayIcon, QStyle,
                            QSplitter, QTextEdit, QComboBox, QLineEdit)""")

    print("\n📌 Для config_editor.py:")
    print("""from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QTextEdit, QLabel, QComboBox, QLineEdit,
                            QGroupBox, QGridLayout, QFileDialog, QMessageBox,
                            QTreeWidget, QTreeWidgetItem, QCheckBox,
                            QSplitter, QScrollArea)""")

    print("\n📌 Для system_monitor.py (если использует графики):")
    print("""from PyQt5.QtChart import QChart, QChartView, QLineSeries, QValueAxis""")


if __name__ == "__main__":
    main()