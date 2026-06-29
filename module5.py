"""
Модуль 5: Создание процедуры и триггера для учёта заказов.
- Процедура GetMaxOrderStats: возвращает данные о лучшем заказчике за период.
- Триггер AfterOrderItemInsert: автоматически пересчитывает сумму заказа.
"""

import pymysql
from config import DB_CONFIG

def mod5():
    connection = None
    cursor = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("[ОК] Подключение к серверу MySQL установлено.")

        cursor.execute("USE BsAll")
        print("[OK] Используется база BsAll.")

        # ============================================================
        # 1. СОЗДАНИЕ ПРОЦЕДУРЫ
        # ============================================================
        # Удаляем старую процедуру, если она есть
        cursor.execute("DROP PROCEDURE IF EXISTS GetMaxOrderStats")
        print("[OK] Старая процедура удалена (если существовала).")

        create_proc_sql = """
        CREATE PROCEDURE GetMaxOrderStats(IN start_date DATE, IN end_date DATE)
        BEGIN
            -- Временная таблица для агрегации по клиентам
            DROP TEMPORARY TABLE IF EXISTS tmp_client_stats;
            CREATE TEMPORARY TABLE tmp_client_stats AS
            SELECT
                c.id AS customer_id,
                c.name AS customer_name,
                COUNT(DISTINCT co.id) AS order_count,
                SUM(oi.quantity) AS total_product_quantity,
                SUM(oi.quantity * product_cost.cost) AS total_sum
            FROM CustomerOrder co
            JOIN Customer c ON co.customer_id = c.id
            JOIN OrderItem oi ON co.id = oi.order_id
            JOIN (
                -- Подзапрос: себестоимость единицы продукции (сумма материалов по спецификации)
                SELECT
                    p.id AS product_id,
                    SUM(m.price * s.quantity) AS cost
                FROM Product p
                JOIN Specification s ON p.id = s.product_id
                JOIN Material m ON s.material_id = m.id
                GROUP BY p.id
            ) AS product_cost ON oi.product_id = product_cost.product_id
            WHERE co.order_date BETWEEN start_date AND end_date
            GROUP BY c.id, c.name;

            -- Находим клиента с максимальной общей суммой
            SELECT
                customer_name AS 'Заказчик',
                order_count AS 'Кол-во заказов',
                total_product_quantity AS 'Кол-во продукции',
                total_sum AS 'Общая сумма'
            FROM tmp_client_stats
            ORDER BY total_sum DESC
            LIMIT 1;

            DROP TEMPORARY TABLE tmp_client_stats;
        END
        """
        cursor.execute(create_proc_sql)
        print("[OK] Процедура GetMaxOrderStats создана.")

        # ============================================================
        # 2. СОЗДАНИЕ ТРИГГЕРА
        # ============================================================
        # Удаляем старый триггер, если он есть
        cursor.execute("DROP TRIGGER IF EXISTS AfterOrderItemInsert")
        print("[OK] Старый триггер удалён (если существовал).")

        create_trigger_sql = """
        CREATE TRIGGER AfterOrderItemInsert
        AFTER INSERT ON OrderItem
        FOR EACH ROW
        BEGIN
            -- Пересчитываем сумму для заказа, к которому относится новая позиция
            -- Сумма = сумма по всем позициям этого заказа (quantity * себестоимость продукта)
            UPDATE CustomerOrder co
            SET co.total_sum = (
                SELECT SUM(oi.quantity * product_cost.cost)
                FROM OrderItem oi
                JOIN (
                    SELECT
                        p.id AS product_id,
                        SUM(m.price * s.quantity) AS cost
                    FROM Product p
                    JOIN Specification s ON p.id = s.product_id
                    JOIN Material m ON s.material_id = m.id
                    GROUP BY p.id
                ) AS product_cost ON oi.product_id = product_cost.product_id
                WHERE oi.order_id = NEW.order_id
            )
            WHERE co.id = NEW.order_id;
        END
        """
        cursor.execute(create_trigger_sql)
        print("[OK] Триггер AfterOrderItemInsert создан.")

        connection.commit()
        print("\n[SUCCESS] Процедура и триггер успешно созданы!")

        # ============================================================
        # 3. ДЕМОНСТРАЦИЯ РАБОТЫ (тестовый вызов процедуры)
        # ============================================================
        print("\n--- Демонстрация работы процедуры ---")
        # Вызовем процедуру с тестовым периодом (например, все даты)
        cursor.callproc('GetMaxOrderStats', ('2025-01-01', '2025-12-31'))
        # Результат процедуры – это SELECT, его нужно прочитать через fetch
        # В MySQL результаты хранимых процедур возвращаются через дополнительные наборы результатов
        # Используем nextset() для получения первого результата
        result = cursor.fetchall()
        if result:
            print("\n=== Лучший заказчик за период ===")
            for row in result:
                print(f"Заказчик: {row[0]}, Заказов: {row[1]}, Продукции: {row[2]}, Сумма: {row[3]}")
        else:
            print("Нет данных за указанный период.")

        # Закрываем курсор, чтобы освободить результаты
        cursor.nextset()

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
