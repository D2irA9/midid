import os
import subprocess
import sys

def open_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.txt')
    if not os.path.exists(readme_path):
        print(f"Файл README.txt не найден по пути: {readme_path}")
        return
    # Открываем в стандартном редакторе
    if sys.platform == 'win32':
        os.startfile(readme_path)
    else:
        # Для Linux/macOS используем xdg-open или open
        try:
            subprocess.Popen(['xdg-open', readme_path])
        except FileNotFoundError:
            try:
                subprocess.Popen(['open', readme_path])  # macOS
            except FileNotFoundError:
                print("Не удалось открыть файл. Откройте его вручную.")