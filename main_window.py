from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QPushButton, 
                             QComboBox, QLineEdit, QLabel, QMessageBox,
                             QDialog, QFormLayout, QDialogButtonBox,
                             QHeaderView, QSplitter, QTextEdit)
from PyQt5.QtCore import Qt
from database import Database

class AddEditDialog(QDialog):
    def __init__(self, table_name, columns, data=None, parent=None):
        super().__init__(parent)
        self.table_name = table_name
        self.columns = columns
        self.data = data or {}
        self.inputs = {}
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle('Редактировать запись' if self.data else 'Добавить запись')
        layout = QFormLayout()
        
        for col in self.columns:
            col_name = col['Field']
            if col_name == 'id_' + self.table_name or 'AUTO_INCREMENT' in str(col.get('Extra', '')):
                continue
                
            label = col_name.replace('_', ' ').title()
            input_widget = QLineEdit()
            
            if self.data and col_name in self.data:
                input_widget.setText(str(self.data[col_name]))
            
            self.inputs[col_name] = input_widget
            layout.addRow(label + ':', input_widget)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        data = {}
        for col_name, input_widget in self.inputs.items():
            value = input_widget.text().strip()
            data[col_name] = value if value else None
        return data

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_table = None
        self.initUI()
        self.load_tables()
    
    def initUI(self):
        self.setWindowTitle('Автосервис')
        self.setGeometry(100, 100, 1200, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        
        top_layout = QHBoxLayout()
        
        self.table_combo = QComboBox()
        self.table_combo.currentTextChanged.connect(self.load_table_data)
        top_layout.addWidget(QLabel('Таблица:'))
        top_layout.addWidget(self.table_combo)
        
        self.add_btn = QPushButton('Добавить')
        self.add_btn.clicked.connect(self.add_record)
        top_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton('Редактировать')
        self.edit_btn.clicked.connect(self.edit_record)
        top_layout.addWidget(self.edit_btn)
        
        top_layout.addStretch()
        main_layout.addLayout(top_layout)
        
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel('Фильтр:'))
        
        self.filter_column_combo = QComboBox()
        self.filter_column_combo.currentTextChanged.connect(self.on_filter_column_changed)
        filter_layout.addWidget(self.filter_column_combo)
        
        self.filter_input = QLineEdit()
        self.filter_input.setPlaceholderText('Значение для фильтрации...')
        filter_layout.addWidget(self.filter_input)
        
        self.filter_status_combo = QComboBox()
        self.filter_status_combo.setVisible(False)
        self.filter_status_combo.currentTextChanged.connect(self.on_status_filter_changed)
        filter_layout.addWidget(self.filter_status_combo)
        
        self.filter_btn = QPushButton('Применить')
        self.filter_btn.clicked.connect(self.apply_filter)
        filter_layout.addWidget(self.filter_btn)
        
        self.clear_filter_btn = QPushButton('Очистить')
        self.clear_filter_btn.clicked.connect(self.clear_filter)
        filter_layout.addWidget(self.clear_filter_btn)
        
        filter_layout.addStretch()
        main_layout.addLayout(filter_layout)
        
        self.table_widget = QTableWidget()
        self.table_widget.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_widget.setSelectionMode(QTableWidget.SingleSelection)
        self.table_widget.setEditTriggers(QTableWidget.NoEditTriggers)
        main_layout.addWidget(self.table_widget)
        
        self.status_label = QLabel('Готово')
        main_layout.addWidget(self.status_label)
        
        central_widget.setLayout(main_layout)
    
    def load_tables(self):
        tables = self.db.get_tables()
        self.table_combo.clear()
        self.table_combo.addItems(tables)
        if tables:
            self.current_table = tables[0]
            self.load_table_data()
    
    def load_table_data(self):
        table_name = self.table_combo.currentText()
        if not table_name:
            return
        
        self.current_table = table_name
        try:
            data = self.db.get_table_data(table_name)
            columns = self.db.get_table_columns(table_name)
            
            self.table_widget.setRowCount(len(data))
            self.table_widget.setColumnCount(len(columns))
            
            headers = [col['Field'] for col in columns]
            self.table_widget.setHorizontalHeaderLabels(headers)
            
            for row_idx, row_data in enumerate(data):
                for col_idx, col_name in enumerate(headers):
                    value = str(row_data.get(col_name, ''))
                    self.table_widget.setItem(row_idx, col_idx, QTableWidgetItem(value))
            
            self.filter_column_combo.clear()
            self.filter_column_combo.addItems(headers)
            
            # Вызываем обработчик для правильной настройки фильтров
            self.on_filter_column_changed()
            
            header = self.table_widget.horizontalHeader()
            header.setSectionResizeMode(QHeaderView.Stretch)
            
            self.status_label.setText(f'Загружено {len(data)} записей из таблицы {table_name}')
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки данных: {str(e)}')
            self.status_label.setText('Ошибка загрузки данных')
    
    def on_filter_column_changed(self):
        column = self.filter_column_combo.currentText()
        
        if self.current_table == 'work_orders' and column == 'status':
            self.filter_input.setVisible(False)
            self.filter_status_combo.setVisible(True)
            
            # Загружаем уникальные статусы
            try:
                statuses = self.db.execute_query("SELECT DISTINCT status FROM work_orders WHERE status IS NOT NULL ORDER BY status")
                status_list = [s.get('status') for s in statuses if s.get('status')]
                
                self.filter_status_combo.clear()
                self.filter_status_combo.addItem('Все статусы')
                self.filter_status_combo.addItems(status_list)
            except Exception as e:
                print(f"Ошибка загрузки статусов: {e}")
        else:
            self.filter_input.setVisible(True)
            self.filter_status_combo.setVisible(False)
    
    def on_status_filter_changed(self):
        if self.filter_status_combo.currentText() == 'Все статусы':
            self.clear_filter()
        else:
            self.apply_filter()
    
    def apply_filter(self):
        if not self.current_table:
            return
        
        column = self.filter_column_combo.currentText()
        
        # Специальная обработка для фильтрации по статусу в work_orders
        if self.current_table == 'work_orders' and column == 'status':
            status = self.filter_status_combo.currentText()
            if status == 'Все статусы' or not status:
                return
            
            try:
                where_clause = "status = %s"
                params = [status]
                data = self.db.get_table_data(self.current_table, where_clause, params)
                
                self.update_table_data(data)
                self.status_label.setText(f'Найдено {len(data)} записей со статусом "{status}"')
                
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Ошибка фильтрации: {str(e)}')
            return
        
        # Обычная текстовая фильтрация для других случаев
        if not self.filter_input.text().strip():
            return
        
        value = self.filter_input.text().strip()
        
        try:
            where_clause = f"{column} LIKE %s"
            params = [f"%{value}%"]
            data = self.db.get_table_data(self.current_table, where_clause, params)
            
            self.update_table_data(data)
            self.status_label.setText(f'Найдено {len(data)} записей')
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка фильтрации: {str(e)}')
    
    def update_table_data(self, data):
        self.table_widget.setRowCount(len(data))
        columns = self.db.get_table_columns(self.current_table)
        headers = [col['Field'] for col in columns]
        
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(headers):
                value = str(row_data.get(col_name, ''))
                self.table_widget.setItem(row_idx, col_idx, QTableWidgetItem(value))
    
    def clear_filter(self):
        self.filter_input.clear()
        self.load_table_data()
    
    def add_record(self):
        if not self.current_table:
            return
        
        columns = self.db.get_table_columns(self.current_table)
        dialog = AddEditDialog(self.current_table, columns, parent=self)
        
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if data:
                try:
                    self.db.insert_record(self.current_table, data)
                    self.load_table_data()
                    QMessageBox.information(self, 'Успех', 'Запись добавлена')
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', f'Ошибка добавления: {str(e)}')
    
    def edit_record(self):
        if not self.current_table:
            return
        
        current_row = self.table_widget.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, 'Внимание', 'Выберите запись для редактирования')
            return
        
        columns = self.db.get_table_columns(self.current_table)
        headers = [col['Field'] for col in columns]
        
        record_data = {}
        for col_idx, col_name in enumerate(headers):
            item = self.table_widget.item(current_row, col_idx)
            if item:
                record_data[col_name] = item.text()
            else:
                record_data[col_name] = ''
        
        dialog = AddEditDialog(self.current_table, columns, record_data, parent=self)
        
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                pk_columns = [col['Field'] for col in columns if col.get('Key') == 'PRI']
                id_column = pk_columns[0] if pk_columns else ('id_' + self.current_table)
                record_id = record_data.get(id_column)
                if record_id:
                    where_clause = f"{id_column} = %s"
                    self.db.update_record(self.current_table, data, where_clause, [record_id])
                    self.load_table_data()
                    QMessageBox.information(self, 'Успех', 'Запись обновлена')
                else:
                    QMessageBox.warning(self, 'Ошибка', 'Не найден ID записи')
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Ошибка обновления: {str(e)}')
    
    def closeEvent(self, event):
        self.db.close()
        event.accept()