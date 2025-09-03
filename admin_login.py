import _sqlite3
from PyQt5 import QtGui
from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
from datetime import datetime


class AdminLoginWindow(QMainWindow):
    def __init__(self, parent=None):
        super(AdminLoginWindow, self).__init__(parent)
        self.setWindowTitle("管理员登录")
        self.setGeometry(300, 300, 600, 500)

        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 创建布局
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 创建标题
        title_label = QLabel("管理员登录")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 30px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)

        # 创建用户名输入框
        user_layout = QHBoxLayout()
        user_label = QLabel("用户名:")
        user_label.setStyleSheet("background-color: rgb(255, 255, 255);")
        font = QtGui.QFont()
        font.setFamily("Agency FB")
        font.setPointSize(18)
        font.setBold(True)
        font.setWeight(75)
        user_label.setFont(font)

        self.user_edit = QLineEdit()
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(14)
        font.setBold(True)
        font.setWeight(75)
        self.user_edit.setFont(font)
        user_layout.addWidget(user_label)
        user_layout.addWidget(self.user_edit)
        layout.addLayout(user_layout)

        # 创建密码输入框
        password_layout = QHBoxLayout()
        password_label = QLabel("密码:")
        password_label.setStyleSheet("background-color: rgb(255, 255, 255);")
        font = QtGui.QFont()
        font.setFamily("Agency FB")
        font.setPointSize(18)
        font.setBold(True)
        font.setWeight(75)
        password_label.setFont(font)

        self.password_edit = QLineEdit()
        font = QtGui.QFont()
        font.setFamily("Times New Roman")
        font.setPointSize(14)
        font.setBold(True)
        font.setWeight(75)
        self.password_edit.setFont(font)
        self.password_edit.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_edit)
        layout.addLayout(password_layout)

        # 创建按钮
        button_layout = QHBoxLayout()
        login_button = QPushButton("登录")
        font = QtGui.QFont()
        font.setFamily("Agency FB")
        font.setPointSize(18)
        font.setBold(True)
        font.setWeight(75)
        login_button.setFont(font)

        cancel_button = QPushButton("取消")
        font = QtGui.QFont()
        font.setFamily("Agency FB")
        font.setPointSize(18)
        font.setBold(True)
        font.setWeight(75)
        cancel_button.setFont(font)

        login_button.clicked.connect(self.login)
        cancel_button.clicked.connect(self.close)

        button_layout.addWidget(login_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)

        # 添加弹性空间
        layout.addStretch()

    def login(self):
        """管理员登录"""
        admin_id = self.user_edit.text()
        password = self.password_edit.text()

        if not admin_id or not password:
            QMessageBox.warning(self, "警告", "<font size=12>用户名和密码不能为空</font>")
            return

        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()

        # 查询管理员
        cursor.execute("SELECT * FROM admin WHERE admin_id=? AND password=? AND status=1", (admin_id, password))
        admin = cursor.fetchone()

        if admin:
            # 更新最后登录时间
            cursor.execute("UPDATE admin SET last_login=? WHERE admin_id=?",
                           (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), admin_id))
            conn.commit()

            # 打开管理员界面
            from admin import Admin_Control
            self.admin = Admin_Control(admin_id)
            self.admin.show()
            self.close()

            if self.parent():
                self.parent().close()
        else:
            QMessageBox.warning(self, "错误", "<font size=12>用户名或密码错误</font>")

        cursor.close()
        conn.close()