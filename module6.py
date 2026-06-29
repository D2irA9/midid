"""
Модуль 6: Архивация заказов по месяцу.
Создаёт архивную таблицу с именем Order_<месяц>, переносит в неё заказы за указанный месяц,
затем удаляет эти заказы из основной таблицы CustomerOrder.
"""

import pymysql
from config import DB_CONFIG
import calendar

def mod6():
    connection = None
    cursor = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("[ОК] Подключение к серверу MySQL установлено.")

        cursor.execute("USE BsAll")
        print("[OK] Используется база BsAll.")

        # Запрашиваем у пользователя месяц и год
        month_input = input("Введите месяц для архивации (например, 'June' или '6'): ").strip()
        year_input = input("Введите год (например, 2025): ").strip()

        # Определяем номер месяца
        try:
            month_num = int(month_input)
            if month_num < 1 or month_num > 12:
                raise ValueError
            month_name = calendar.month_name[month_num].lower()
        except ValueError:
            # Возможно, введено название месяца
            month_name = month_input.lower().strip()
            # Преобразуем в номер месяца
            month_num = None
            for i, name in enumerate(calendar.month_name[1:], 1):
                if name.lower() == month_name:
                    month_num = i
                    break
            if month_num is None:
                print("[ERROR] Некорректный месяц. Используйте число (1-12) или название (например, June).")
                return

        year = int(year_input)
        start_date = f"{year}-{month_num:02d}-01"
        # Последний день месяца
        last_day = calendar.monthrange(year, month_num)[1]
        end_date = f"{year}-{month_num:02d}-{last_day}"

        # Имя архивной таблицы
        archive_table = f"Order_{month_name}"

        print(f"\nАрхивация заказов за {month_name} {year} (с {start_date} по {end_date})")
        print(f"Архивная таблица: {archive_table}")

        # ============================================================
        # 1. Создание архивной таблицы (если не существует)
        # ============================================================
        # Скопируем структуру таблицы CustomerOrder без данных
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {archive_table} LIKE CustomerOrder
        """)
        print(f"[OK] Архивная таблица {archive_table} создана/проверена.")

        # Добавим поле archived_date для хранения даты архивации (опционально)
        try:
            cursor.execute(f"ALTER TABLE {archive_table} ADD COLUMN archived_date DATETIME")
        except pymysql.MySQLError as e:
            if 'Duplicate column name' in str(e):
                pass
            else:
                raise
        print(f"[OK] В архивную таблицу добавлено поле archived_date.")

        # ============================================================
        # 2. Перенос данных из CustomerOrder в архивную таблицу
        # ============================================================
        # Переносим только заказы за указанный месяц
        insert_sql = f"""
            INSERT INTO {archive_table} (id, order_number, order_date, customer_id, total_sum, archived_date)
            SELECT id, order_number, order_date, customer_id, total_sum, NOW()
            FROM CustomerOrder
            WHERE order_date BETWEEN %s AND %s
        """
        cursor.execute(insert_sql, (start_date, end_date))
        affected = cursor.rowcount
        print(f"[OK] Перенесено {affected} заказов в архивную таблицу.")

        if affected == 0:
            print("[INFO] Нет заказов за указанный период. Архивация не требуется.")
            connection.commit()
            return

        # ============================================================
        # 3. Удаление перенесённых заказов из основной таблицы
        # ============================================================
        delete_sql = """
            DELETE FROM CustomerOrder
            WHERE order_date BETWEEN %s AND %s
        """
        cursor.execute(delete_sql, (start_date, end_date))
        deleted = cursor.rowcount
        print(f"[OK] Удалено {deleted} заказов из основной таблицы.")

        connection.commit()
        print("\n[SUCCESS] Архивация завершена успешно!")

        # Дополнительно: покажем список архивных таблиц
        cursor.execute("SHOW TABLES LIKE 'Order_%'")
        tables = cursor.fetchall()
        print("\nСуществующие архивные таблицы:")
        for table in tables:
            print(f"  - {table[0]}")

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