import os
import sqlite3


def init_db():
    base_dir = os.path.dirname(__file__)
    db_path = os.path.join(base_dir, "avto_servis.db")

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    try:
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS clients (
                id_client INTEGER PRIMARY KEY AUTOINCREMENT,
                fio TEXT,
                phone TEXT,
                email TEXT,
                registration_date DATE
            );

            CREATE TABLE IF NOT EXISTS vehicles (
                id_vehicle INTEGER PRIMARY KEY AUTOINCREMENT,
                id_client INTEGER,
                brand TEXT,
                model TEXT,
                year INTEGER,
                vin TEXT,
                license_plate TEXT,
                current_mileage INTEGER,
                FOREIGN KEY (id_client) REFERENCES clients(id_client)
            );

            CREATE TABLE IF NOT EXISTS service_price_list (
                id_service INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name TEXT,
                service_category TEXT,
                standard_price REAL,
                estimated_time_hours REAL,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS work_orders (
                id_work_order INTEGER PRIMARY KEY AUTOINCREMENT,
                id_client INTEGER,
                id_vehicle INTEGER,
                id_mechanic INTEGER,
                creation_date DATE,
                planned_completion_date DATE,
                actual_completion_date DATE,
                status TEXT,
                total_cost REAL,
                paid_amount REAL,
                current_mileage INTEGER,
                client_complaints TEXT,
                FOREIGN KEY (id_client) REFERENCES clients(id_client),
                FOREIGN KEY (id_vehicle) REFERENCES vehicles(id_vehicle)
            );

            CREATE TABLE IF NOT EXISTS mechanics (
                id_mechanic INTEGER PRIMARY KEY AUTOINCREMENT,
                fio TEXT,
                specialization TEXT,
                hourly_rate REAL,
                phone TEXT,
                hire_date DATE
            );

            CREATE TABLE IF NOT EXISTS work_order_services (
                id_wo_service INTEGER PRIMARY KEY AUTOINCREMENT,
                id_work_order INTEGER,
                id_service INTEGER,
                quantity INTEGER,
                actual_price REAL,
                work_start_time DATETIME,
                work_end_time DATETIME,
                is_completed INTEGER,
                FOREIGN KEY (id_work_order) REFERENCES work_orders(id_work_order),
                FOREIGN KEY (id_service) REFERENCES service_price_list(id_service)
            );

            CREATE TABLE IF NOT EXISTS used_parts (
                id_used_part INTEGER PRIMARY KEY AUTOINCREMENT,
                id_work_order INTEGER,
                id_work_category INTEGER,
                part_name TEXT,
                part_number TEXT,
                quantity INTEGER,
                unit_price REAL,
                supplier TEXT,
                FOREIGN KEY (id_work_order) REFERENCES work_orders(id_work_order)
            );
            """
        )

        cursor.execute("SELECT COUNT(*) FROM clients")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO clients (fio, phone, email, registration_date) VALUES (?, ?, ?, ?)",
                [
                    ("Иванов Иван Иванович", "79150001122", "ivanov@mail.ru", "2023-01-12"),
                    ("Петров Сергей Олегович", "79160004567", "petrov.sergey@mail.ru", "2023-03-08"),
                    ("Грибоедова Юлия Алексеевна", "491766551234", "y.griboe@mail.com", "2024-02-15"),
                ],
            )

        cursor.execute("SELECT COUNT(*) FROM vehicles")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                """
                INSERT INTO vehicles (id_client, brand, model, year, vin, license_plate, current_mileage)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (1, "Toyota", "Camry", 2018, "JTNB11HK203456789", "А123ВС77", 125000),
                    (1, "Kia", "Rio", 2020, "XW8BC241300987654", "В456КЕ77", 78000),
                    (2, "BMW", "X5", 2019, "WBAKS41000L123456", "Е777РТ177", 102000),
                ],
            )

        cursor.execute("SELECT COUNT(*) FROM mechanics")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO mechanics (fio, specialization, hourly_rate, phone, hire_date) VALUES (?, ?, ?, ?, ?)",
                [
                    ("Сидоров Алексей Николаевич", "Двигатель, трансмиссия", 1200, "79151112233", "2020-04-01"),
                    ("Орлов Дмитрий Сергеевич", "Ходовая часть", 1100, "79153334455", "2021-06-15"),
                    ("Müller Hans", "Электрика", 30, "491751234567", "2022-09-10"),
                ],
            )

        cursor.execute("SELECT COUNT(*) FROM service_price_list")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                """
                INSERT INTO service_price_list (service_name, service_category, standard_price, estimated_time_hours, description)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    ("Замена масла", "ТО", 3500, 1.0, "Замена масла и масляного фильтра"),
                    ("Диагностика двигателя", "Диагностика", 2500, 1.0, "Комплексная диагностика"),
                    ("Замена тормозных колодок", "Ремонт", 4500, 2.0, "Передние или задние колодки"),
                    ("Шиномонтаж", "Шиномонтаж", 2000, 1.5, "Сезонная смена шин"),
                    ("Кузовной ремонт", "Кузовной ремонт", 8000, 4.0, "Ремонт кузовных элементов"),
                    ("Электрика", "Электрика", 3000, 2.5, "Ремонт электропроводки"),
                ],
            )

        cursor.execute("SELECT COUNT(*) FROM work_orders")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                """
                INSERT INTO work_orders (
                    id_client, id_vehicle, id_mechanic, creation_date, planned_completion_date,
                    actual_completion_date, status, total_cost, paid_amount, current_mileage, client_complaints
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (1, 1, 1, "2024-03-01", "2024-03-02", "2024-03-02", "Выполнен", 8000, 8000, 126000, "Шум в двигателе"),
                    (1, 2, 2, "2024-04-10", "2024-04-11", "2024-04-11", "В работе", 4500, 0, 78500, "Скрип при торможении"),
                    (2, 3, 3, "2024-05-03", "2024-05-04", "2024-05-04", "Выполнен", 180, 180, 34500, "Ошибка по электрике на панели"),
                ],
            )

        cursor.execute("SELECT COUNT(*) FROM work_order_services")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                """
                INSERT INTO work_order_services (
                    id_work_order, id_service, quantity, actual_price, work_start_time, work_end_time, is_completed
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (1, 1, 1, 3500, "2024-03-01 10:00:00", "2024-03-01 11:00:00", 1),
                    (1, 2, 1, 2500, "2024-03-01 11:30:00", "2024-03-01 13:00:00", 1),
                    (2, 3, 1, 4500, "2024-04-10 12:00:00", None, 0),
                ],
            )

        cursor.execute("SELECT COUNT(*) FROM used_parts")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                """
                INSERT INTO used_parts (id_work_order, part_name, part_number, quantity, unit_price, supplier, id_work_category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (1, "Масляный фильтр", "MF-2045", 1, 800, "АвтоДеталь", None),
                    (1, "Масло 5W-30", "OIL-5W30", 4, 600, "Total", None),
                    (2, "Тормозные колодки", "BRK-9012", 1, 2500, "Brembo", None),
                ],
            )

        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()