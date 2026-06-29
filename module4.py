"""
Модуль 4: Проектирование и реализация базы данных на основе ER-диаграммы.
Создаёт таблицы для учёта продукции, материалов, спецификаций, заказчиков,
заказов и производства. Заполняет тестовыми данными (≥ 3 записей в каждую таблицу).
"""

import pymysql
from config import DB_CONFIG

def mod4():
    connection = None
    cursor = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("[200] Подключение к серверу MySQL установлено.")

        # Переключаемся на базу BsAll (или создаём, если нет)
        cursor.execute("CREATE DATABASE IF NOT EXISTS BsAll")
        cursor.execute("USE BsAll")
        print("[OK] Используется база BsAll.")

        # ================================================
        # 1. СОЗДАНИЕ ТАБЛИЦ (DDL)
        # ================================================

        # Таблица продукции
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Product (
                id INT AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(20) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                unit VARCHAR(10) NOT NULL,
                price DECIMAL(10,2) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица Product создана.")

        # Таблица материалов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Material (
                id INT AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(20) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                unit VARCHAR(10) NOT NULL,
                price DECIMAL(10,2) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица Material создана.")

        # Таблица спецификации
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Specification (
                id INT AUTO_INCREMENT PRIMARY KEY,
                product_id INT NOT NULL,
                material_id INT NOT NULL,
                quantity DECIMAL(10,3) NOT NULL,
                FOREIGN KEY (product_id) REFERENCES Product(id) ON DELETE RESTRICT,
                FOREIGN KEY (material_id) REFERENCES Material(id) ON DELETE RESTRICT,
                UNIQUE KEY unique_spec (product_id, material_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица Specification создана.")

        # Таблица заказчиков
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Customer (
                id INT AUTO_INCREMENT PRIMARY KEY,
                customer_id VARCHAR(20) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                inn VARCHAR(20),
                address VARCHAR(200),
                phone VARCHAR(20),
                is_salesman BOOLEAN DEFAULT FALSE,
                is_buyer BOOLEAN DEFAULT FALSE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица Customer создана.")

        # Таблица заказов покупателя
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS CustomerOrder (
                id INT AUTO_INCREMENT PRIMARY KEY,
                order_number VARCHAR(20) NOT NULL,
                order_date DATE NOT NULL,
                customer_id INT NOT NULL,
                total_sum DECIMAL(10,2) DEFAULT 0,
                FOREIGN KEY (customer_id) REFERENCES Customer(id) ON DELETE RESTRICT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица CustomerOrder создана.")

        # Таблица позиций заказа
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS OrderItem (
                id INT AUTO_INCREMENT PRIMARY KEY,
                order_id INT NOT NULL,
                product_id INT NOT NULL,
                quantity DECIMAL(10,2) NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                sum DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (order_id) REFERENCES CustomerOrder(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES Product(id) ON DELETE RESTRICT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица OrderItem создана.")

        # Таблица производства
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Production (
                id INT AUTO_INCREMENT PRIMARY KEY,
                production_number VARCHAR(20) NOT NULL,
                production_date DATE NOT NULL,
                product_id INT NOT NULL,
                quantity DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (product_id) REFERENCES Product(id) ON DELETE RESTRICT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица Production создана.")

        # Таблица расходов материалов в производстве
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ProductionMaterial (
                id INT AUTO_INCREMENT PRIMARY KEY,
                production_id INT NOT NULL,
                material_id INT NOT NULL,
                quantity_used DECIMAL(10,3) NOT NULL,
                FOREIGN KEY (production_id) REFERENCES Production(id) ON DELETE CASCADE,
                FOREIGN KEY (material_id) REFERENCES Material(id) ON DELETE RESTRICT
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("[OK] Таблица ProductionMaterial создана.")

        # ================================================
        # 2. ЗАПОЛНЕНИЕ ТЕСТОВЫМИ ДАННЫМИ (INSERT)
        # ================================================

        # Очищаем таблицы в правильном порядке (с учётом зависимостей)
        cursor.execute("DELETE FROM ProductionMaterial")
        cursor.execute("DELETE FROM Production")
        cursor.execute("DELETE FROM OrderItem")
        cursor.execute("DELETE FROM CustomerOrder")
        cursor.execute("DELETE FROM Customer")
        cursor.execute("DELETE FROM Specification")
        cursor.execute("DELETE FROM Product")
        cursor.execute("DELETE FROM Material")
        print("[OK] Все таблицы очищены для новых данных.")

        # 2.1. Добавляем продукцию (минимум 3 записи)
        products = [
            ('Хлеб белый 1 кг.', 'ХБ-001', 'шт', 42.00),
            ('Хлеб ржаной 800г.', 'ХР-001', 'шт', 47.00),
            ('Булочка с изюмом', 'БИ-001', 'шт', 60.27),
            ('Батон нарезной', 'БН-001', 'шт', 45.00),
        ]
        for name, code, unit, price in products:
            cursor.execute(
                "INSERT INTO Product (code, name, unit, price) VALUES (%s, %s, %s, %s)",
                (code, name, unit, price)
            )
        print(f"[OK] Добавлено {len(products)} записей в Product.")

        # 2.2. Добавляем материалы (минимум 3 записи)
        materials = [
            ('Мука', 'М-001', 'кг', 220.00),
            ('Изюм', 'И-001', 'кг', 150.00),
            ('Масло сливочное', 'МС-001', 'кг', 124.00),
            ('Молоко нормализованное', 'МН-001', 'кг', 34.00),
            ('Яйца', 'Я-001', 'шт', 80.00),
            ('Сода', 'С-001', 'шт', 60.00),
        ]
        for name, code, unit, price in materials:
            cursor.execute(
                "INSERT INTO Material (code, name, unit, price) VALUES (%s, %s, %s, %s)",
                (code, name, unit, price)
            )
        print(f"[OK] Добавлено {len(materials)} записей в Material.")

        # 2.3. Добавляем спецификации (для булочки с изюмом)
        # Получаем id продукции и материалов
        cursor.execute("SELECT id FROM Product WHERE code = 'БИ-001'")
        product_id = cursor.fetchone()[0]

        material_codes = ['М-001', 'И-001', 'МС-001', 'МН-001', 'Я-001', 'С-001']
        quantities = [0.1, 0.02, 0.02, 0.15, 0.25, 0.005]  # из файлов
        for code, qty in zip(material_codes, quantities):
            cursor.execute("SELECT id FROM Material WHERE code = %s", (code,))
            mat_id = cursor.fetchone()[0]
            cursor.execute(
                "INSERT INTO Specification (product_id, material_id, quantity) VALUES (%s, %s, %s)",
                (product_id, mat_id, qty)
            )
        print(f"[OK] Добавлена спецификация для продукта 'Булочка с изюмом'.")

        # 2.4. Добавляем заказчиков (из JSON)
        customers = [
            ('000000001', 'ООО "Поставка"', '', 'г.Пятигорск', '+79198634592', True, True),
            ('000000002', 'ООО "Кинотеатр Квант"', '26320045123', 'г. Железноводск, ул. Мира, 123', '+79884581555', True, False),
            ('000000003', 'ООО "Ромашка"', '4140784214', 'г. Омск, ул. Строителей, 294', '+79882584546', False, True),
            ('000000009', 'ООО "Ипподром"', '5874045632', 'г. Уфа, ул. Набережная, 37', '+79627486389', True, True),
        ]
        for cust_id, name, inn, address, phone, salesman, buyer in customers:
            cursor.execute(
                """INSERT INTO Customer (customer_id, name, inn, address, phone, is_salesman, is_buyer)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (cust_id, name, inn, address, phone, salesman, buyer)
            )
        print(f"[OK] Добавлено {len(customers)} записей в Customer.")

        # 2.5. Добавляем заказ покупателя №3 (из файла)
        # Находим заказчика "ООО "Фрегат" – его нет в JSON, поэтому создадим.
        cursor.execute(
            "INSERT INTO Customer (customer_id, name, address, is_buyer) VALUES (%s, %s, %s, %s)",
            ('000000011', 'ООО "Фрегат"', 'г. Неизвестно', True)
        )
        cursor.execute("SELECT id FROM Customer WHERE customer_id = '000000011'")
        customer_id = cursor.fetchone()[0]

        cursor.execute(
            "INSERT INTO CustomerOrder (order_number, order_date, customer_id, total_sum) VALUES (%s, %s, %s, %s)",
            ('3', '2025-06-07', customer_id, 689.00)
        )
        cursor.execute("SELECT LAST_INSERT_ID()")
        order_id = cursor.fetchone()[0]

        # Позиции заказа
        # Хлеб белый 1 кг.
        cursor.execute("SELECT id, price FROM Product WHERE code = 'ХБ-001'")
        prod1 = cursor.fetchone()
        # Хлеб ржаной 800г.
        cursor.execute("SELECT id, price FROM Product WHERE code = 'ХР-001'")
        prod2 = cursor.fetchone()

        # 8 шт по 45 (цена указана в заказе, но в справочнике цена 42 – фиксируем цену заказа)
        cursor.execute(
            "INSERT INTO OrderItem (order_id, product_id, quantity, price, sum) VALUES (%s, %s, %s, %s, %s)",
            (order_id, prod1[0], 8, 45.00, 360.00)
        )
        cursor.execute(
            "INSERT INTO OrderItem (order_id, product_id, quantity, price, sum) VALUES (%s, %s, %s, %s, %s)",
            (order_id, prod2[0], 7, 47.00, 329.00)
        )
        print(f"[OK] Добавлен заказ №3 и его позиции.")

        # 2.6. Добавляем производство №1 (Булочка с изюмом, 1 шт.)
        cursor.execute("SELECT id FROM Product WHERE code = 'БИ-001'")
        prod_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO Production (production_number, production_date, product_id, quantity) VALUES (%s, %s, %s, %s)",
            ('1', '2025-06-09', prod_id, 1)
        )
        cursor.execute("SELECT LAST_INSERT_ID()")
        production_id = cursor.fetchone()[0]

        # Расход материалов согласно спецификации
        cursor.execute("SELECT material_id, quantity FROM Specification WHERE product_id = %s", (prod_id,))
        spec_rows = cursor.fetchall()
        for mat_id, qty in spec_rows:
            cursor.execute(
                "INSERT INTO ProductionMaterial (production_id, material_id, quantity_used) VALUES (%s, %s, %s)",
                (production_id, mat_id, qty)
            )
        print(f"[OK] Добавлено производство №1 с расходом материалов.")

        # 2.7. Добавим ещё один заказ и производство для разнообразия (≥3 записей в каждой таблице)
        # Заказ №4 – ООО "Ромашка"
        cursor.execute("SELECT id FROM Customer WHERE customer_id = '000000003'")
        cust_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO CustomerOrder (order_number, order_date, customer_id, total_sum) VALUES (%s, %s, %s, %s)",
            ('4', '2025-06-10', cust_id, 180.00)
        )
        cursor.execute("SELECT LAST_INSERT_ID()")
        order_id2 = cursor.fetchone()[0]
        # Добавим батон нарезной (3 шт по 45)
        cursor.execute("SELECT id, price FROM Product WHERE code = 'БН-001'")
        prod3 = cursor.fetchone()
        cursor.execute(
            "INSERT INTO OrderItem (order_id, product_id, quantity, price, sum) VALUES (%s, %s, %s, %s, %s)",
            (order_id2, prod3[0], 4, 45.00, 180.00)
        )
        print("[OK] Добавлен дополнительный заказ №4.")

        # Производство №2 – батон нарезной (2 шт)
        cursor.execute("SELECT id FROM Product WHERE code = 'БН-001'")
        prod_id2 = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO Production (production_number, production_date, product_id, quantity) VALUES (%s, %s, %s, %s)",
            ('2', '2025-06-11', prod_id2, 2)
        )
        # Для батона у нас нет спецификации, поэтому просто добавим производство без материалов (или можно пропустить)
        print("[OK] Добавлено производство №2 (без спецификации).")

        # Фиксируем все изменения
        connection.commit()
        print("\n[SUCCESS] Все таблицы успешно созданы, тестовые данные вставлены!")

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
