from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QComboBox,
    QDateEdit,
    QTimeEdit,
    QStackedWidget,
    QFrame,
)
from PyQt5.QtCore import QDate, QTime, Qt

from database import Database


class ClientWindow(QMainWindow):
    def __init__(self, client_id: int):
        super().__init__()
        self.client_id = int(client_id)
        self.db = Database()

        self.setWindowTitle("Кабинет клиента")
        self.setMinimumSize(1000, 650)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(8)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)
        self.header_label = QLabel("Кабинет клиента")
        self.header_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        top_bar.addWidget(self.header_label)
        top_bar.addStretch()
        root_layout.addLayout(top_bar)

        content_row = QHBoxLayout()
        content_row.setSpacing(12)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(10, 10, 10, 10)
        sidebar_layout.setSpacing(6)

        self.nav_booking_btn = QPushButton("Запись")
        self.nav_status_btn = QPushButton("Заказы")
        self.nav_history_btn = QPushButton("История")

        self.nav_booking_btn.clicked.connect(lambda: self._navigate(0))
        self.nav_status_btn.clicked.connect(lambda: self._navigate(1))
        self.nav_history_btn.clicked.connect(lambda: self._navigate(2))

        sidebar_layout.addWidget(self.nav_booking_btn)
        sidebar_layout.addWidget(self.nav_status_btn)
        sidebar_layout.addWidget(self.nav_history_btn)
        sidebar_layout.addStretch()
        self.sidebar.setLayout(sidebar_layout)
        self.sidebar.setFixedWidth(160)

        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_booking_page())
        self.pages.addWidget(self._build_status_page())
        self.pages.addWidget(self._build_history_page())

        content_row.addWidget(self.sidebar)
        content_row.addWidget(self.pages, 1)
        root_layout.addLayout(content_row, 1)

        self.status_label = QLabel("")
        self.status_label.setObjectName("status")
        self.status_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        root_layout.addWidget(self.status_label)

        central_widget.setLayout(root_layout)

        self.setStyleSheet(
            """
            QMainWindow { background: #ffffff; }
            QLabel#status { color: #666666; padding: 4px 2px; }
            QFrame#sidebar { background: #f5f5f5; border: 1px solid #e6e6e6; border-radius: 6px; }
            QPushButton { padding: 8px 10px; }
            QFrame#sidebar QPushButton { text-align: left; background: transparent; border: 0px; }
            QFrame#sidebar QPushButton:hover { background: #eaeaea; border-radius: 4px; }
            """
        )

        self._load_client_header()
        self._load_vehicles()
        self._load_categories()
        self._load_orders_status()
        self._load_history()
        self._navigate(0)

    def closeEvent(self, event):
        self.db.close()
        event.accept()

    def _set_status(self, text: str):
        self.status_label.setText(text)

    def _navigate(self, index: int):
        self.pages.setCurrentIndex(index)

        self.nav_booking_btn.setEnabled(index != 0)
        self.nav_status_btn.setEnabled(index != 1)
        self.nav_history_btn.setEnabled(index != 2)

        if index == 1:
            self._load_orders_status()
        if index == 2:
            self._load_history()

    def _build_booking_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)

        title = QLabel("Запись на обслуживание")
        layout.addWidget(title)

        car_row = QHBoxLayout()
        car_row.addWidget(QLabel("Автомобиль"))
        self.vehicle_combo = QComboBox()
        car_row.addWidget(self.vehicle_combo, 1)
        layout.addLayout(car_row)

        cat_row = QHBoxLayout()
        cat_row.addWidget(QLabel("Категория"))
        self.category_combo = QComboBox()
        cat_row.addWidget(self.category_combo, 1)
        layout.addLayout(cat_row)

        dt_row = QHBoxLayout()
        dt_row.addWidget(QLabel("Дата"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        dt_row.addWidget(self.date_edit)
        dt_row.addSpacing(10)
        dt_row.addWidget(QLabel("Время"))
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        dt_row.addWidget(self.time_edit)
        dt_row.addStretch()
        layout.addLayout(dt_row)

        action_row = QHBoxLayout()
        action_row.addStretch()
        self.create_booking_btn = QPushButton("Создать заявку")
        self.create_booking_btn.clicked.connect(self._create_booking)
        action_row.addWidget(self.create_booking_btn)
        layout.addLayout(action_row)

        layout.addStretch()
        page.setLayout(layout)
        return page

    def _build_status_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)

        title = QLabel("Статус заказ-нарядов")
        layout.addWidget(title)

        self.status_table = QTableWidget()
        self.status_table.setColumnCount(6)
        self.status_table.setHorizontalHeaderLabels(
            ["ID", "Создан", "Статус", "Авто", "Категория работ", "Стоимость"]
        )
        self.status_table.setAlternatingRowColors(True)
        self.status_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.status_table, 1)

        page.setLayout(layout)
        return page

    def _build_history_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)

        title = QLabel("История обслуживания")
        layout.addWidget(title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels(
            ["ID", "Дата", "Авто", "Категории работ", "Виды работ", "Стоимость"]
        )
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.history_table, 1)

        page.setLayout(layout)
        return page

    def _load_client_header(self):
        row = self.db.execute_query(
            "SELECT fio, phone FROM clients WHERE id_client = %s", [self.client_id]
        )
        if row:
            fio = row[0].get("fio") or ""
            phone = row[0].get("phone") or ""
            self.header_label.setText(f"Клиент: {fio} ({phone})")

    def _load_vehicles(self):
        self.vehicle_combo.clear()
        vehicles = self.db.execute_query(
            """
            SELECT id_vehicle, brand, model, license_plate
            FROM vehicles
            WHERE id_client = %s
            ORDER BY id_vehicle
            """,
            [self.client_id],
        )
        for v in vehicles:
            text = f"{v.get('brand','')} {v.get('model','')} ({v.get('license_plate','')})"
            self.vehicle_combo.addItem(text, v.get("id_vehicle"))

    def _load_categories(self):
        base_categories = [
            "ТО",
            "Диагностика",
            "Шиномонтаж",
            "Кузовной ремонт",
            "Электрика",
        ]

        rows = self.db.execute_query(
            "SELECT DISTINCT service_category FROM service_price_list ORDER BY service_category"
        )
        db_categories = [r.get("service_category") for r in rows if r.get("service_category")]

        categories = []
        for c in base_categories + db_categories:
            if c not in categories:
                categories.append(c)

        self.category_combo.clear()
        self.category_combo.addItems(categories)

    def _create_booking(self):
        vehicle_id = self.vehicle_combo.currentData()
        if not vehicle_id:
            self._set_status("Выберите автомобиль")
            return

        category = self.category_combo.currentText().strip()
        if not category:
            self._set_status("Выберите категорию")
            return

        planned_date = self.date_edit.date().toString("yyyy-MM-dd")
        time_str = self.time_edit.time().toString("HH:mm")

        mileage_row = self.db.execute_query(
            "SELECT current_mileage FROM vehicles WHERE id_vehicle = %s", [vehicle_id]
        )
        mileage = None
        if mileage_row:
            mileage = mileage_row[0].get("current_mileage")

        try:
            # Сначала создаем заказ
            query = (
                "INSERT INTO work_orders (id_client, id_vehicle, id_mechanic, creation_date, "
                "planned_completion_date, actual_completion_date, status, total_cost, paid_amount, current_mileage, client_complaints) "
                "VALUES (%s, %s, %s, DATE('now'), %s, %s, %s, %s, %s, %s, %s)"
            )
            params = [
                self.client_id,
                vehicle_id,
                None,
                planned_date,
                None,
                "Запланирован",
                0,
                0,
                mileage,
                f"Запись: {category}, время {time_str}",
            ]
            
            self.db.execute_query(query, params)
            
            # Получаем ID созданного заказа
            order_id_row = self.db.execute_query("SELECT last_insert_rowid()")
            order_id = order_id_row[0].get("last_insert_rowid()") if order_id_row else None
            
            if order_id:
                # Ищем услугу по категории в прайс-листе
                service_row = self.db.execute_query(
                    "SELECT id_service, standard_price FROM service_price_list WHERE service_category = %s LIMIT 1",
                    [category]
                )
                
                if service_row:
                    service_id = service_row[0].get("id_service")
                    standard_price = service_row[0].get("standard_price") or 0
                    # Создаем запись в work_order_services для отображения категории
                    self.db.execute_query(
                        "INSERT INTO work_order_services (id_work_order, id_service, quantity, actual_price, is_completed) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        [order_id, service_id, 1, standard_price, 0]
                    )
                    
                    # Обновляем общую стоимость заказа
                    self.db.execute_query(
                        "UPDATE work_orders SET total_cost = %s WHERE id_work_order = %s",
                        [standard_price, order_id]
                    )
            
            self._load_orders_status()
            self._load_history()
            self._set_status("Заявка создана")
        except Exception as e:
            self._set_status(f"Ошибка: {str(e)}")

    def _load_orders_status(self):
        rows = self.db.execute_query(
            """
            SELECT
                wo.id_work_order,
                wo.creation_date,
                wo.status,
                v.brand,
                v.model,
                wo.total_cost,
                GROUP_CONCAT(DISTINCT spl.service_category) AS categories
            FROM work_orders wo
            LEFT JOIN vehicles v ON v.id_vehicle = wo.id_vehicle
            LEFT JOIN work_order_services wos ON wos.id_work_order = wo.id_work_order
            LEFT JOIN service_price_list spl ON spl.id_service = wos.id_service
            WHERE wo.id_client = %s
            GROUP BY wo.id_work_order
            ORDER BY wo.id_work_order DESC
            """,
            [self.client_id],
        )

        self.status_table.setRowCount(len(rows))
        for r_i, r in enumerate(rows):
            car = f"{r.get('brand','')} {r.get('model','')}".strip()
            categories = r.get("categories") or "Не указана"
            values = [
                r.get("id_work_order"),
                r.get("creation_date"),
                r.get("status"),
                car,
                categories,
                r.get("total_cost"),
            ]
            for c_i, val in enumerate(values):
                self.status_table.setItem(r_i, c_i, QTableWidgetItem(str(val or "")))

        self.status_table.resizeColumnsToContents()
        self._set_status(f"Заказов: {len(rows)}")

    def _load_history(self):
        rows = self.db.execute_query(
            """
            SELECT
                wo.id_work_order,
                COALESCE(wo.actual_completion_date, wo.creation_date) AS work_date,
                v.brand,
                v.model,
                GROUP_CONCAT(DISTINCT spl.service_category) AS categories,
                GROUP_CONCAT(spl.service_name, ', ') AS works,
                wo.total_cost
            FROM work_orders wo
            LEFT JOIN vehicles v ON v.id_vehicle = wo.id_vehicle
            LEFT JOIN work_order_services wos ON wos.id_work_order = wo.id_work_order
            LEFT JOIN service_price_list spl ON spl.id_service = wos.id_service
            WHERE wo.id_client = %s
            GROUP BY wo.id_work_order
            ORDER BY wo.id_work_order DESC
            """,
            [self.client_id],
        )

        self.history_table.setRowCount(len(rows))
        for r_i, r in enumerate(rows):
            car = f"{r.get('brand','')} {r.get('model','')}".strip()
            categories = r.get("categories") or "Не указана"
            values = [
                r.get("id_work_order"),
                r.get("work_date"),
                car,
                categories,
                r.get("works") or "",
                r.get("total_cost"),
            ]
            for c_i, val in enumerate(values):
                self.history_table.setItem(r_i, c_i, QTableWidgetItem(str(val or "")))

        self.history_table.resizeColumnsToContents()
        self._set_status(f"История: {len(rows)} записей")
