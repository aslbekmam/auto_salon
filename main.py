import sys
from PyQt5.QtWidgets import QApplication
from login_window import LoginWindow
from main_window import MainWindow
from client_window import ClientWindow

def main():
    app = QApplication(sys.argv)
    
    login = LoginWindow()
    login.show()
    
    app.exec_()

    creds = login.get_credentials()
    if not creds:
        sys.exit(0)

    if creds.get('role') == 'admin':
        main_window = MainWindow()
        main_window.show()
        sys.exit(app.exec_())

    if creds.get('role') == 'client' and creds.get('client_id'):
        client_window = ClientWindow(creds.get('client_id'))
        client_window.show()
        sys.exit(app.exec_())

    sys.exit(0)

if __name__ == '__main__':
    main()
