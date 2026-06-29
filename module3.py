"""
Модуль 3: Резервное копирование и восстановление базы данных BsAll.
Используются утилиты mysqldump и mysql из командной строки.
"""

import subprocess
import os
from datetime import datetime
from config import DB_CONFIG
import shutil
import pymysql

# Папка для бэкапов
BACKUP_DIR = os.path.join(os.path.dirname(__file__), 'backups')
os.makedirs(BACKUP_DIR, exist_ok=True)

def find_executable(name):
    """Ищет исполняемый файл в PATH и стандартных папках MySQL."""
    path = shutil.which(name)
    if path:
        return path
    possible_paths = [
        r"C:\Program Files\MySQL\MySQL Server 8.0\bin",
        r"C:\Program Files\MySQL\MySQL Server 5.7\bin",
        r"C:\Program Files (x86)\MySQL\MySQL Server 8.0\bin",
        r"C:\Program Files (x86)\MySQL\MySQL Server 5.7\bin",
        r"C:\xampp\mysql\bin",
        r"C:\wamp\bin\mysql\mysql8.0.31\bin",
    ]
    for dir_path in possible_paths:
        full_path = os.path.join(dir_path, name + ('.exe' if os.name == 'nt' else ''))
        if os.path.exists(full_path):
            return full_path
    return None

MYSQLDUMP_PATH = find_executable('mysqldump')
MYSQL_PATH = find_executable('mysql')

def create_database_if_not_exists(db_name='BsAll'):
    """Создаёт базу данных, если она не существует, через pymysql."""
    try:
        conn = pymysql.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
        cursor.close()
        conn.close()
        print(f"[OK] База данных {db_name} создана/проверена (если не существовала).")
    except Exception as e:
        print(f"[ERROR] Не удалось создать базу {db_name}: {e}")

def backup_database(db_name='BsAll'):
    """Создаёт резервную копию базы данных с помощью mysqldump."""
    if MYSQLDUMP_PATH is None:
        print("[ERROR] Утилита mysqldump не найдена.")
        return None

    # Убеждаемся, что база существует (создаём, если нет)
    create_database_if_not_exists(db_name)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(BACKUP_DIR, f'{db_name}_{timestamp}.sql')

    cmd = [
        MYSQLDUMP_PATH,
        f'--host={DB_CONFIG["host"]}',
        f'--user={DB_CONFIG["user"]}',
        f'--password={DB_CONFIG["password"]}',
        '--single-transaction',
        '--routines',
        '--triggers',
        db_name
    ]

    try:
        with open(backup_file, 'w', encoding='utf-8') as f:
            subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, check=True)
        print(f'[OK] Резервная копия создана: {backup_file}')
        return backup_file
    except subprocess.CalledProcessError as e:
        print(f'[ERROR] Ошибка при создании бэкапа: {e.stderr.decode()}')
        return None
    except Exception as e:
        print(f'[ERROR] {e}')
        return None

def restore_database(backup_file, db_name='BsAll'):
    """Восстанавливает базу данных из файла дампа, предварительно создавая БД."""
    if MYSQL_PATH is None:
        print("[ERROR] Утилита mysql не найдена.")
        return False

    if not os.path.exists(backup_file):
        print(f'[ERROR] Файл бэкапа не найден: {backup_file}')
        return False

    # Создаём базу, если её нет
    create_database_if_not_exists(db_name)

    cmd = [
        MYSQL_PATH,
        f'--host={DB_CONFIG["host"]}',
        f'--user={DB_CONFIG["user"]}',
        f'--password={DB_CONFIG["password"]}',
        db_name
    ]

    try:
        with open(backup_file, 'r', encoding='utf-8') as f:
            subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, check=True)
        print(f'[OK] База данных {db_name} успешно восстановлена из {backup_file}')
        return True
    except subprocess.CalledProcessError as e:
        print(f'[ERROR] Ошибка при восстановлении: {e.stderr.decode()}')
        return False
    except Exception as e:
        print(f'[ERROR] {e}')
        return False