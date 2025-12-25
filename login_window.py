from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
import hashlib

from database import Database

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.success = False
        self.role = None
        self.client_id = None
        self.db = Database()
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle('Авторизация')
        self.setFixedSize(250, 150)
        
        layout = QVBoxLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Логин')
        layout.addWidget(self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Пароль')
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        login_btn = QPushButton('Войти')
        login_btn.clicked.connect(self.check_login)
        layout.addWidget(login_btn)
        
        self.setLayout(layout)
        self.center_on_screen()
    
    def center_on_screen(self):
        from PyQt5.QtWidgets import QApplication
        frame_geometry = self.frameGeometry()
        screen_center = QApplication.desktop().screen().rect().center()
        frame_geometry.moveCenter(screen_center)
        self.move(frame_geometry.topLeft())
    
    def check_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Введите логин и пароль')
            return
        
        if username == 'admin' and password == 'admin':
            self.success = True
            self.role = 'admin'
            self.client_id = None
            self.close()
            return

        if username == 'client' and password == 'client':
            client_rows = self.db.execute_query(
                "SELECT MIN(id_client) AS id_client FROM clients"
            )
            client_id = None
            if client_rows:
                client_id = client_rows[0].get('id_client')

            if client_id:
                self.success = True
                self.role = 'client'
                self.client_id = client_id
                self.close()
                return

        QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')
    
    def get_credentials(self):
        if not self.success:
            return None
        return {
            'success': True,
            'role': self.role,
            'client_id': self.client_id,
        }

    def closeEvent(self, event):
        self.db.close()
        event.accept()
