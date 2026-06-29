""" Модуль 1 """

"""
    1. Создание пользователя `sa`

    a) Откравает MySQL W.. -> File -> New Query Tab
    Запрос на нового пользователя

    ```
        CREATE USER 'sa'@'localhost' IDENTIFIED BY 'D_03';
    ```
    Цифра своя и тд.

   б) Не обходимые прова для пользователя
    ```
        GRANT ALL PRIVILEGES ON *.* TO 'sa'@'localhost' WITH GRANT OPTION;
        FLUSH PRIVILEGES;
    ```

    в) Проверка создания пользователя
    ```
        SELECT User, Host FROM mysql.user WHERE User = 'sa';
    ```

    г) Запуск на молнию
    
    2. Код
    
    а) Установка библиотеки pymysql
    ```
        pip install pymysql
    ```
"""
import pymysql
import random
import string
from config import DB_CONFIG, USER_PREFIX, DB_PREFIX, COUNT_USERS, PASSWORD_LENGTH
from module2 import ENCRYPTION_KEY, decrypt_and_show

def generate_password(length):
    """Генерирует случайный пароль заданной длины"""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def create_database_if_not_exists(cursor, db_name):
    """Создаёт базу данных, если она не существует"""
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")

def create_user_if_not_exists(cursor, username, host, password):
    """Создаёт пользователя, если он не существует"""
    cursor.execute(f"CREATE USER IF NOT EXISTS '{username}'@'{host}' IDENTIFIED BY '{password}'")

def grant_privileges_on_db(cursor, username, host, db_name):
    """
    Даёт пользователю полные права на указанную базу данных,
    но без права GRANT OPTION (чтобы не мог выдавать права другим).
    """
    # Даём все привилегии на все таблицы в этой БД
    cursor.execute(f"GRANT ALL PRIVILEGES ON {db_name}.* TO '{username}'@'{host}'")
    # Явно запрещаем глобальные привилегии, которые могут дать возможность создавать БД или управлять правами
    # В MySQL, если пользователь имеет глобальные привилегии, они перекрывают. Мы их не давали, поэтому запрет выполнен.

def insert_user_record(cursor, username, password, key):
    """
    Вставляет запись в таблицу Users с зашифрованным паролем.
    Использует встроенную функцию MySQL AES_ENCRYPT.
    """
    cursor.execute(
        "INSERT INTO BsAll.Users (Username, Password) VALUES (%s, AES_ENCRYPT(%s, %s))",
        (username, password, key)
    )

def mod1():
    connection = None
    cursor = None

    try:
        # 1. Подключаемся к серверу
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("[ОК] Подключение к серверу MySQL установлено.")

        #Создание BsAll
        create_database_if_not_exists(cursor, "BsAll")
        print("[ОК] База данных BsAll создана.")

        # 3. Переключаемся на базу BsAll и создаём таблицу Users
        cursor.execute("USE BsAll")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                ID INT AUTO_INCREMENT PRIMARY KEY,
                Username VARCHAR(50) NOT NULL,
                Password VARBINARY(255) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[ОК] Таблица Users создана в BsAll.")

        # Очистим таблицу Users от старых записей, если они есть (чтобы не дублировать)
        cursor.execute("DELETE FROM Users")
        print("[ОК] Таблица Users очищена для новых данных.")

        # 4. Цикл создания пользователей, баз и назначения прав
        for i in range(1, COUNT_USERS + 1):
            username = f"{USER_PREFIX}{i}"
            db_name = f"{DB_PREFIX}{i}"
            password = generate_password(PASSWORD_LENGTH)

            # Создаём базу данных
            create_database_if_not_exists(cursor, db_name)
            print(f"[{i:2d}] База {db_name} создана/проверена.")

            # Создаём пользователя
            create_user_if_not_exists(cursor, username, 'localhost', password)
            print(f"[{i:2d}] Пользователь {username} создан/проверен.")

            # Назначаем права: полный доступ к своей БД, без GRANT OPTION
            grant_privileges_on_db(cursor, username, 'localhost', db_name)
            print(f"[{i:2d}] Права на {db_name} выданы пользователю {username} (без возможности передачи прав).")

            # Сохраняем запись в таблицу Users
            insert_user_record(cursor, username, password, ENCRYPTION_KEY)
            print(f"[{i:2d}] Запись о {username} добавлена в Users.")

            print("-" * 50)

        # Фиксируем все изменения
        connection.commit()
        print("\n[SUCCESS] Все пользователи, базы данных и права созданы успешно!")

        # Выведем итоговую таблицу Users
        cursor.execute("SELECT * FROM BsAll.Users")
        rows = cursor.fetchall()
        print("\n=== Содержимое таблицы Users ===")
        for row in rows:
            print(f"ID: {row[0]}, Username: {row[1]}, Password: {row[2]}")

    except pymysql.MySQLError as e:
        print(f"\n[ERROR] Ошибка MySQL: {e}")
        if connection:
            connection.rollback()

    except Exception as e:
        print(f"\n[ERROR] Ошибка: {e}")
        if connection:
            connection.rollback()

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
            print("[INFO] Соединение закрыто.")

