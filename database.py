import os
import sqlite3

class Database:
    def __init__(self):
        self.connection = None
        self.db_path = os.path.join(os.path.dirname(__file__), 'data', 'avto_servis.db')
        self.connect()
    
    def connect(self):
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.execute_query("PRAGMA foreign_keys = ON")
            return True
        except Exception:
            return False
    
    def _normalize_query(self, query: str) -> str:
        return query.replace('%s', '?')
    
    def execute_query(self, query, params=None):
        try:
            normalized_query = self._normalize_query(query)
            cursor = self.connection.cursor()
            cursor.execute(normalized_query, params or [])
 
            if normalized_query.strip().upper().startswith('SELECT'):
                rows = cursor.fetchall()
                cursor.close()
                return [dict(row) for row in rows]
 
            self.connection.commit()
            last_id = cursor.lastrowid
            rowcount = cursor.rowcount
            cursor.close()
            return last_id if normalized_query.strip().upper().startswith('INSERT') else rowcount
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            raise e
    
    def get_tables(self):
        tables = []
        try:
            rows = self.execute_query(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
            for row in rows:
                tables.append(row['name'])
        except Exception:
            return []
        return tables
    
    def get_table_data(self, table_name, where_clause=None, params=None):
        query = f"SELECT * FROM {table_name}"
        if where_clause:
            query += f" WHERE {where_clause}"
        return self.execute_query(query, params)
    
    def insert_record(self, table_name, data):
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        return self.execute_query(query, list(data.values()))
    
    def update_record(self, table_name, data, where_clause, where_params):
        set_clause = ', '.join([f"{key} = %s" for key in data.keys()])
        query = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"
        params = list(data.values()) + where_params
        return self.execute_query(query, params)
    
    def delete_record(self, table_name, where_clause, params):
        query = f"DELETE FROM {table_name} WHERE {where_clause}"
        return self.execute_query(query, params)
    
    def get_table_columns(self, table_name):
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"PRAGMA table_info({table_name})")
            pragma_rows = cursor.fetchall()
            cursor.close()
 
            columns = []
            for row in pragma_rows:
                field_name = row[1]
                col_type = row[2]
                not_null = bool(row[3])
                default_value = row[4]
                is_pk = bool(row[5])
 
                extra = ''
                if is_pk and str(col_type).upper().startswith('INTEGER'):
                    extra = 'AUTO_INCREMENT'
 
                columns.append({
                    'Field': field_name,
                    'Type': col_type,
                    'Null': 'NO' if not_null else 'YES',
                    'Key': 'PRI' if is_pk else '',
                    'Default': default_value,
                    'Extra': extra,
                })
 
            return columns
        except Exception:
            return []
    
    def close(self):
        if self.connection:
            self.connection.close()
