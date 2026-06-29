"""
Модуль 7: Приложение для анализа заказов (Tkinter).
Реализует фильтрацию по клиенту, сортировку, поиск с подсветкой,
отображение общего количества заказов и продукции.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from config import DB_CONFIG

class OrdersApp:
    """Главное приложение для работы с заказами."""

    def __init__(self, root):
        self.root = root
        self.root.title("Работа с заказами – ООО Молочный комбинат 'Полесье'")
        self.root.geometry("1000x600")
        self.root.minsize(800, 400)

        # Переменные для хранения состояния
        self.current_filter = None   # ID клиента для фильтрации
        self.current_order_by = None # Поле для сортировки
        self.current_order_dir = 'ASC'
        self.all_data = []           # список словарей с данными
        self.tree_rows = {}          # сопоставление item_id -> индекс в all_data

        # Создаём интерфейс
        self.create_widgets()
        self.load_customers()
        self.load_data()

    def create_widgets(self):
        """Создаёт все виджеты интерфейса."""
        # Верхняя панель: фильтр по клиенту + кнопки
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(top_frame, text="Выберите заказчика:").pack(side=tk.LEFT, padx=5)
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(top_frame, textvariable=self.customer_var, width=30)
        self.customer_combo.pack(side=tk.LEFT, padx=5)
        self.customer_combo.bind('<<ComboboxSelected>>', self.on_customer_selected)

        self.filter_btn = ttk.Button(top_frame, text="Фильтровать", command=self.filter_by_client)
        self.filter_btn.pack(side=tk.LEFT, padx=5)

        self.show_all_btn = ttk.Button(top_frame, text="Показать все", command=self.show_all)
        self.show_all_btn.pack(side=tk.LEFT, padx=5)

        # Панель поиска
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(search_frame, text="Введите строку поиска:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_btn = ttk.Button(search_frame, text="Найти", command=self.search_data)
        self.search_btn.pack(side=tk.LEFT, padx=5)

        # Таблица (Treeview)
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ('customer_name', 'city', 'phone', 'order_date', 'total_quantity')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings')

        # Настраиваем заголовки
        col_names = {
            'customer_name': 'Заказчик',
            'city': 'Город',
            'phone': 'Телефон',
            'order_date': 'Дата заказа',
            'total_quantity': 'Количество продукции'
        }
        for col in columns:
            self.tree.heading(col, text=col_names[col], command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, width=150, anchor='center')

        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Нижняя панель: сортировка + статистика
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=5)

        # Сортировка
        sort_frame = ttk.Frame(bottom_frame)
        sort_frame.pack(side=tk.LEFT, padx=10)

        ttk.Label(sort_frame, text="Выберите поле для сортировки:").pack(side=tk.LEFT)
        self.sort_field_var = tk.StringVar()
        sort_options = ['Заказчик', 'Город', 'Количество продукции']
        self.sort_field_combo = ttk.Combobox(sort_frame, textvariable=self.sort_field_var,
                                             values=sort_options, width=20)
        self.sort_field_combo.pack(side=tk.LEFT, padx=5)
        self.sort_field_combo.bind('<<ComboboxSelected>>', self.on_sort_field_selected)

        # Переключатели направления сортировки
        self.sort_dir_var = tk.StringVar(value='ASC')
        ttk.Radiobutton(sort_frame, text="По возрастанию", variable=self.sort_dir_var,
                        value='ASC', command=self.apply_sort).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(sort_frame, text="По убыванию", variable=self.sort_dir_var,
                        value='DESC', command=self.apply_sort).pack(side=tk.LEFT, padx=5)

        # Статистика
        stats_frame = ttk.Frame(bottom_frame)
        stats_frame.pack(side=tk.RIGHT, padx=10)

        self.total_orders_var = tk.StringVar(value="Всего заказов: 0")
        self.total_products_var = tk.StringVar(value="Всего заказанной продукции: 0")

        ttk.Label(stats_frame, textvariable=self.total_orders_var).pack(side=tk.LEFT, padx=10)
        ttk.Label(stats_frame, textvariable=self.total_products_var).pack(side=tk.LEFT, padx=10)

    def load_customers(self):
        """Загружает список клиентов для ComboBox."""
        try:
            conn = pymysql.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Customer ORDER BY name")
            rows = cursor.fetchall()
            customers = [{'id': row[0], 'name': row[1]} for row in rows]
            self.customers = customers
            self.customer_combo['values'] = [c['name'] for c in customers]
            # сохраняем словарь для поиска ID по имени
            self.customer_name_to_id = {c['name']: c['id'] for c in customers}
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список клиентов: {e}")

    def load_data(self, client_id=None, order_by=None, order_dir='ASC'):
        """
        Загружает данные из БД с фильтром по клиенту и сортировкой.
        Сохраняет данные в self.all_data и обновляет таблицу.
        """
        try:
            conn = pymysql.connect(**DB_CONFIG)
            cursor = conn.cursor()

            # Базовый запрос
            query = """
                SELECT 
                    c.name AS customer_name,
                    c.address AS city,
                    c.phone AS phone,
                    co.order_date AS order_date,
                    COALESCE(SUM(oi.quantity), 0) AS total_quantity
                FROM CustomerOrder co
                JOIN Customer c ON co.customer_id = c.id
                LEFT JOIN OrderItem oi ON co.id = oi.order_id
            """
            where_clause = ""
            params = []

            if client_id is not None:
                where_clause = " WHERE c.id = %s"
                params.append(client_id)

            group_by = " GROUP BY co.id, c.name, c.address, c.phone, co.order_date"

            order_clause = ""
            if order_by:
                # Преобразуем отображаемое имя в имя столбца
                field_map = {
                    'Заказчик': 'c.name',
                    'Город': 'c.address',
                    'Количество продукции': 'total_quantity'
                }
                if order_by in field_map:
                    order_clause = f" ORDER BY {field_map[order_by]} {order_dir}"

            full_query = query + where_clause + group_by + order_clause
            cursor.execute(full_query, params)
            rows = cursor.fetchall()

            self.all_data = []
            for row in rows:
                self.all_data.append({
                    'customer_name': row[0],
                    'city': row[1],
                    'phone': row[2],
                    'order_date': row[3].strftime('%d.%m.%Y') if row[3] else '',
                    'total_quantity': row[4]
                })

            cursor.close()
            conn.close()

            # Обновляем таблицу
            self.update_tree(self.all_data)
            self.update_stats(self.all_data)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

    def update_tree(self, data):
        """Обновляет Treeview из списка словарей."""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.tree_rows = {}
        for idx, record in enumerate(data):
            values = (
                record['customer_name'],
                record['city'],
                record['phone'],
                record['order_date'],
                record['total_quantity']
            )
            item = self.tree.insert('', tk.END, values=values)
            self.tree_rows[item] = idx

        # Сбрасываем подсветку
        self.clear_highlight()

    def update_stats(self, data):
        """Обновляет статистику (всего заказов и продукции)."""
        total_orders = len(data)
        total_products = sum(record['total_quantity'] for record in data)
        self.total_orders_var.set(f"Всего заказов: {total_orders}")
        self.total_products_var.set(f"Всего заказанной продукции: {int(total_products)}")

    def filter_by_client(self):
        """Фильтрует по выбранному клиенту."""
        selected_name = self.customer_var.get()
        if selected_name and selected_name in self.customer_name_to_id:
            client_id = self.customer_name_to_id[selected_name]
            self.current_filter = client_id
            self.load_data(client_id=client_id,
                           order_by=self.current_order_by,
                           order_dir=self.current_order_dir)
        else:
            messagebox.showwarning("Предупреждение", "Выберите клиента из списка.")

    def show_all(self):
        """Показывает все заказы (сбрасывает фильтр)."""
        self.current_filter = None
        self.customer_var.set('')
        self.load_data(order_by=self.current_order_by,
                       order_dir=self.current_order_dir)

    def sort_by_column(self, col):
        """Сортировка по клику на заголовок столбца."""
        # Отображаемое имя столбца -> имя в данных
        col_map = {
            'customer_name': 'Заказчик',
            'city': 'Город',
            'phone': 'Телефон',
            'order_date': 'Дата заказа',
            'total_quantity': 'Количество продукции'
        }
        sort_field = col_map.get(col, None)
        if sort_field:
            # Переключаем направление сортировки
            current_dir = self.current_order_dir
            new_dir = 'DESC' if current_dir == 'ASC' else 'ASC'
            self.current_order_dir = new_dir
            self.current_order_by = sort_field
            # Загружаем данные с сортировкой
            self.load_data(client_id=self.current_filter,
                           order_by=self.current_order_by,
                           order_dir=self.current_order_dir)

    def on_sort_field_selected(self, event):
        """Выбор поля сортировки из выпадающего списка."""
        self.apply_sort()

    def apply_sort(self):
        """Применяет текущие настройки сортировки."""
        sort_field = self.sort_field_var.get()
        sort_dir = self.sort_dir_var.get()
        if sort_field:
            self.current_order_by = sort_field
            self.current_order_dir = sort_dir
            self.load_data(client_id=self.current_filter,
                           order_by=self.current_order_by,
                           order_dir=self.current_order_dir)

    def search_data(self):
        """Поиск по строке и подсветка совпадающих строк."""
        search_text = self.search_var.get().strip().lower()
        self.clear_highlight()
        if not search_text:
            return

        # Проходим по всем строкам и ищем совпадения в любом поле
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            # Проверяем каждое значение
            matched = False
            for val in values:
                if val and search_text in str(val).lower():
                    matched = True
                    break
            if matched:
                self.tree.tag_configure('search_highlight', background='yellow')
                self.tree.item(item, tags=('search_highlight',))

        # Если ничего не найдено, показываем сообщение
        if not self.tree.tag_has('search_highlight'):
            messagebox.showinfo("Поиск", "Совпадений не найдено.")

    def clear_highlight(self):
        """Убирает подсветку со всех строк."""
        for item in self.tree.get_children():
            self.tree.item(item, tags=())

    def on_customer_selected(self, event):
        """Обработчик выбора клиента в ComboBox – сразу фильтруем."""
        self.filter_by_client()

def run_gui():
    """Запускает основное окно приложения."""
    root = tk.Tk()
    app = OrdersApp(root)
    root.mainloop()
