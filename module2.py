"""
Модуль 2: Ключ шифрования и функции расшифровки.
"""

import pymysql

# Секретный ключ
ENCRYPTION_KEY = 'MySecretKey_2026'

def decrypt_and_show(db_config):
    """
    Расшифровывает пароли из таблицы Users и выводит в консоль.
    Принимает словарь с настройками подключения.
    """
    connection = None
    cursor = None

    try:
        connection = pymysql.connect(**db_config)
        cursor = connection.cursor()
        cursor.execute("USE BsAll")
        cursor.execute(
            "SELECT ID, Username, AES_DECRYPT(Password, %s) AS DecryptedPassword FROM Users",
            (ENCRYPTION_KEY,)
        )
        rows = cursor.fetchall()
        print("\n=== Расшифрованные пароли ===")
        for row in rows:
            decrypted = row[2].decode('utf-8') if row[2] else None
            print(f"ID: {row[0]}, Username: {row[1]}, Password: {decrypted}")

    except Exception as e:
        print(f"[ERROR] {e}")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()