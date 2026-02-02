#!/usr/bin/env python3
"""
Простой тест для проверки Qt
"""

import sys
import os

# Устанавливаем путь к плагинам
os.environ[
    'QT_QPA_PLATFORM_PLUGIN_PATH'] = r'W:\Рабочее пространство\pattern\rpa_framework\venv\Lib\site-packages\PyQt5\qt5\plugins'

print("Testing Qt installation...")
print(f"Plugin path: {os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']}")

try:
    from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout
    from PyQt5.QtCore import Qt

    print("✅ PyQt5 imported successfully")

    # Создаем простое приложение
    app = QApplication(sys.argv)

    window = QWidget()
    window.setWindowTitle("Qt Test - SUCCESS!")
    window.resize(400, 300)

    layout = QVBoxLayout()

    label1 = QLabel("🎉 PyQt5 is working!")
    label1.setAlignment(Qt.AlignCenter)
    label1.setStyleSheet("font-size: 18px; font-weight: bold; margin: 20px;")
    layout.addWidget(label1)

    label2 = QLabel(f"Plugin path:\n{os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']}")
    label2.setAlignment(Qt.AlignCenter)
    label2.setStyleSheet("font-size: 12px; margin: 10px;")
    layout.addWidget(label2)

    label3 = QLabel(f"Python: {sys.version.split()[0]}\nPlatform: {sys.platform}")
    label3.setAlignment(Qt.AlignCenter)
    label3.setStyleSheet("font-size: 10px; color: gray; margin: 10px;")
    layout.addWidget(label3)

    window.setLayout(layout)
    window.show()

    print("✅ Qt application created successfully")
    print("✅ If you see a window, Qt is working!")

    sys.exit(app.exec_())

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please install PyQt5: pip install PyQt5")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback

    traceback.print_exc()

    print("\n💡 Try these solutions:")
    print("1. Check if the plugin path exists")
    print("2. Try alternative path: venv\\Lib\\site-packages\\PyQt5\\Qt5\\plugins")
    print("3. Reinstall PyQt5: pip uninstall PyQt5 && pip install PyQt5")

input("\nPress Enter to exit...")