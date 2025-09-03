import os
import sys
from pathlib import Path

import _sqlite3
from PyQt5 import QtCore
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton, QTabWidget, QTableWidget, QTableWidgetItem,
                            QMessageBox, QDialog, QLineEdit, QComboBox, QDateEdit)
from datetime import datetime, timedelta

from db_utils import DBManager
from main import Gui

FILE = Path(__file__).resolve()
ROOT = FILE.parents[0]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))  # add ROOT to PATH
ROOT = Path(os.path.relpath(ROOT, Path.cwd()))  # relative

model_dir = 'runs/detect/train/weights/best.pt'

class Admin_Control(QMainWindow):
    def __init__(self, admin_id):
        super(Admin_Control, self).__init__()
        self.admin_id = admin_id
        self.setWindowTitle("管理员控制面板")
        self.setGeometry(100, 100, 1200, 800)
        self.db_manager = DBManager()
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建布局
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # 创建标题
        title_label = QLabel("管理员控制面板")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)
        
        # 创建选项卡
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)
        
        # 添加用户管理选项卡
        tab_widget.addTab(self.create_user_management_tab(), "用户管理")
        
        # 添加系统监控选项卡
        tab_widget.addTab(self.create_system_monitor_tab(), "系统监控")
        
        # 添加系统设置选项卡
        tab_widget.addTab(self.create_system_settings_tab(), "系统设置")
        
        # 创建按钮布局
        button_layout = QHBoxLayout()
        
        # 创建进入检测界面按钮
        detection_button = QPushButton("进入检测界面")
        detection_button.clicked.connect(self.open_detection_interface)
        button_layout.addWidget(detection_button)
        
        # 创建退出按钮
        logout_button = QPushButton("退出登录")
        logout_button.clicked.connect(self.logout)
        button_layout.addWidget(logout_button)
        
        # 添加按钮布局到主布局
        layout.addLayout(button_layout)
        
    def create_user_management_tab(self):
        """创建用户管理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # 创建用户列表
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(6)
        self.user_table.setHorizontalHeaderLabels(["用户ID", "创建时间", "最后登录", "状态", "操作", ""])
        layout.addWidget(self.user_table)
        
        # 创建按钮
        button_layout = QHBoxLayout()
        refresh_button = QPushButton("刷新")
        add_user_button = QPushButton("添加用户")
        
        refresh_button.clicked.connect(self.refresh_user_table)
        add_user_button.clicked.connect(self.add_user)
        
        button_layout.addWidget(refresh_button)
        button_layout.addWidget(add_user_button)
        layout.addLayout(button_layout)
        
        # 初始化用户表格
        self.refresh_user_table()
        
        return widget
        
    def create_system_monitor_tab(self):
        """创建系统监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # 创建统计信息
        stats_layout = QHBoxLayout()
        
        # 用户统计
        user_stats = QWidget()
        user_stats_layout = QVBoxLayout()
        user_stats.setLayout(user_stats_layout)
        user_stats_layout.addWidget(QLabel("用户统计"))
        self.user_count_label = QLabel("总用户数: 0")
        self.active_user_label = QLabel("活跃用户: 0")
        user_stats_layout.addWidget(self.user_count_label)
        user_stats_layout.addWidget(self.active_user_label)
        stats_layout.addWidget(user_stats)
        
        # 检测统计
        detection_stats = QWidget()
        detection_stats_layout = QVBoxLayout()
        detection_stats.setLayout(detection_stats_layout)
        detection_stats_layout.addWidget(QLabel("检测统计"))
        self.detection_count_label = QLabel("总检测次数: 0")
        self.object_count_label = QLabel("总检测目标: 0")
        detection_stats_layout.addWidget(self.detection_count_label)
        detection_stats_layout.addWidget(self.object_count_label)
        stats_layout.addWidget(detection_stats)
        
        # 系统日志
        system_log_stats = QWidget()
        system_log_stats_layout = QVBoxLayout()
        system_log_stats.setLayout(system_log_stats_layout)
        system_log_stats_layout.addWidget(QLabel("系统日志"))
        self.log_count_label = QLabel("总日志数: 0")
        self.error_count_label = QLabel("错误日志: 0")
        system_log_stats_layout.addWidget(self.log_count_label)
        system_log_stats_layout.addWidget(self.error_count_label)
        stats_layout.addWidget(system_log_stats)
        
        layout.addLayout(stats_layout)
        
        # 创建日志表格
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(3)
        self.log_table.setHorizontalHeaderLabels(["时间", "类型", "内容"])
        layout.addWidget(self.log_table)
        
        # 创建按钮
        button_layout = QHBoxLayout()
        refresh_button = QPushButton("刷新")
        export_button = QPushButton("导出日志")
        
        refresh_button.clicked.connect(self.refresh_system_monitor)
        export_button.clicked.connect(self.export_logs)
        
        button_layout.addWidget(refresh_button)
        button_layout.addWidget(export_button)
        layout.addLayout(button_layout)
        
        # 初始化系统监控
        self.refresh_system_monitor()
        
        return widget
        
    def create_system_settings_tab(self):
        """创建系统设置选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # 创建管理员设置
        admin_group = QWidget()
        admin_layout = QVBoxLayout()
        admin_group.setLayout(admin_layout)
        admin_layout.addWidget(QLabel("管理员设置"))
        
        # 修改密码
        password_layout = QHBoxLayout()
        old_password_label = QLabel("原密码:")
        self.old_password_edit = QLineEdit()
        self.old_password_edit.setEchoMode(QLineEdit.Password)
        new_password_label = QLabel("新密码:")
        self.new_password_edit = QLineEdit()
        self.new_password_edit.setEchoMode(QLineEdit.Password)
        confirm_password_label = QLabel("确认密码:")
        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setEchoMode(QLineEdit.Password)
        
        password_layout.addWidget(old_password_label)
        password_layout.addWidget(self.old_password_edit)
        password_layout.addWidget(new_password_label)
        password_layout.addWidget(self.new_password_edit)
        password_layout.addWidget(confirm_password_label)
        password_layout.addWidget(self.confirm_password_edit)
        
        admin_layout.addLayout(password_layout)
        
        # 修改密码按钮
        change_password_button = QPushButton("修改密码")
        change_password_button.clicked.connect(self.change_password)
        admin_layout.addWidget(change_password_button)
        
        layout.addWidget(admin_group)
        
        # 添加弹性空间
        layout.addStretch()
        
        return widget
        
    def refresh_user_table(self):
        """刷新用户表格"""
        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()
        
        # 查询用户
        cursor.execute("SELECT user_id, create_time, last_login, status FROM user")
        users = cursor.fetchall()
        
        # 设置表格行数
        self.user_table.setRowCount(len(users))
        
        # 填充表格
        for i, user in enumerate(users):
            user_id = user[0]
            create_time = user[1]
            last_login = user[2]
            status = user[3]
            
            # 设置单元格
            self.user_table.setItem(i, 0, QTableWidgetItem(user_id))
            self.user_table.setItem(i, 1, QTableWidgetItem(create_time))
            self.user_table.setItem(i, 2, QTableWidgetItem(last_login))
            self.user_table.setItem(i, 3, QTableWidgetItem("正常" if status == 1 else "禁用"))
            
            # 创建操作按钮
            if status == 1:
                disable_button = QPushButton("禁用")
                disable_button.clicked.connect(lambda checked, uid=user_id: self.disable_user(uid))
                self.user_table.setCellWidget(i, 4, disable_button)
            else:
                enable_button = QPushButton("启用")
                enable_button.clicked.connect(lambda checked, uid=user_id: self.enable_user(uid))
                self.user_table.setCellWidget(i, 4, enable_button)
                
            # 创建删除按钮
            delete_button = QPushButton("删除")
            delete_button.clicked.connect(lambda checked, uid=user_id: self.delete_user(uid))
            self.user_table.setCellWidget(i, 5, delete_button)
                
        cursor.close()
        conn.close()
        
    def add_user(self):
        """添加用户"""
        dialog = AddUserDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_user_table()
            
    def disable_user(self, user_id):
        """禁用用户"""
        reply = QMessageBox.question(
            self,
            "确认", 
            f"确定要禁用用户 {user_id} 吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 连接数据库
            conn = _sqlite3.connect("fruit.db")
            cursor = conn.cursor()
            
            # 更新用户状态
            cursor.execute("UPDATE user SET status=0 WHERE user_id=?", (user_id,))
            
            # 记录操作日志
            cursor.execute('''
            INSERT INTO user_management_log 
            (admin_id, user_id, operation_type, operation_time, operation_desc)
            VALUES (?, ?, ?, ?, ?)
            ''', (self.admin_id, user_id, "禁用用户", datetime.now().strftime('%Y-%m-%d %H:%M:%S'), f"管理员禁用了用户 {user_id}"))
            conn.commit()
            self.db_manager.log_system_event("INFO",f"管理员禁用了用户 {user_id}")

            cursor.close()
            conn.close()
            
            # 刷新用户表格
            self.refresh_user_table()
            
    def enable_user(self, user_id):
        """启用用户"""
        reply = QMessageBox.question(
            self,
            "确认", 
            f"确定要启用用户 {user_id} 吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 连接数据库
            conn = _sqlite3.connect("fruit.db")
            cursor = conn.cursor()
            
            # 更新用户状态
            cursor.execute("UPDATE user SET status=1 WHERE user_id=?", (user_id,))
            
            # 记录操作日志
            cursor.execute('''
            INSERT INTO user_management_log 
            (admin_id, user_id, operation_type, operation_time, operation_desc)
            VALUES (?, ?, ?, ?, ?)
            ''', (self.admin_id, user_id, "启用用户", datetime.now().strftime('%Y-%m-%d %H:%M:%S'), f"管理员启用了用户 {user_id}"))
            conn.commit()

            self.db_manager.log_system_event("INFO", f"管理员启用了用户 {user_id}")

            cursor.close()
            conn.close()
            
            # 刷新用户表格
            self.refresh_user_table()
            
    def delete_user(self, user_id):
        """删除用户"""
        reply = QMessageBox.question(
            self,
            "确认", 
            f"确定要删除用户 {user_id} 吗？此操作不可恢复！",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 连接数据库
            conn = _sqlite3.connect("fruit.db")
            cursor = conn.cursor()
            
            # 记录操作日志
            cursor.execute('''
            INSERT INTO user_management_log 
            (admin_id, user_id, operation_type, operation_time, operation_desc)
            VALUES (?, ?, ?, ?, ?)
            ''', (self.admin_id, user_id, "删除用户", datetime.now().strftime('%Y-%m-%d %H:%M:%S'), f"管理员删除了用户 {user_id}"))
            # 删除用户
            cursor.execute("DELETE FROM user WHERE user_id=?", (user_id,))
            
            conn.commit()

            self.db_manager.log_system_event("INFO", f"管理员删除了用户 {user_id}")
            cursor.close()
            conn.close()

            # 刷新用户表格
            self.refresh_user_table()
            
    def refresh_system_monitor(self):
        """刷新系统监控"""
        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()
        
        # 查询用户统计
        cursor.execute("SELECT COUNT(*) FROM user")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user WHERE last_login > ?", 
                     ((datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d %H:%M:%S'),))
        active_user_count = cursor.fetchone()[0]
        
        # 查询检测统计
        cursor.execute("SELECT COUNT(*) FROM results")
        detection_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(total_objects) FROM results")
        object_count = cursor.fetchone()[0] or 0
        
        # 查询日志统计
        cursor.execute("SELECT COUNT(*) FROM system_log")
        log_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM system_log WHERE log_type='ERROR'")
        error_count = cursor.fetchone()[0]
        
        # 更新统计信息
        self.user_count_label.setText(f"总用户数: {user_count}")
        self.active_user_label.setText(f"活跃用户: {active_user_count}")
        self.detection_count_label.setText(f"总检测次数: {detection_count}")
        self.object_count_label.setText(f"总检测目标: {object_count}")
        self.log_count_label.setText(f"总日志数: {log_count}")
        self.error_count_label.setText(f"错误日志: {error_count}")
        
        # 查询系统日志
        cursor.execute("""
        SELECT log_time, log_type, log_content 
        FROM system_log 
        ORDER BY log_time DESC 
        LIMIT 100
        """)
        logs = cursor.fetchall()
        
        # 设置表格行数
        self.log_table.setRowCount(len(logs))
        
        # 填充表格
        for i, log in enumerate(logs):
            log_time = log[0]
            log_type = log[1]
            log_content = log[2]
            
            # 设置单元格
            self.log_table.setItem(i, 0, QTableWidgetItem(log_time))
            self.log_table.setItem(i, 1, QTableWidgetItem(log_type))
            self.log_table.setItem(i, 2, QTableWidgetItem(log_content))
                
        cursor.close()
        conn.close()
        
    def export_logs(self):
        """导出日志"""
        from PyQt5.QtWidgets import QFileDialog
        import csv
        import time
        
        # 选择保存路径
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出日志", f"system_logs_{time.strftime('%Y%m%d-%H%M%S')}.csv", "CSV文件 (*.csv)"
        )
        
        if not file_path:
            return
            
        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()
        
        # 查询系统日志
        cursor.execute("""
        SELECT log_time, log_type, log_content 
        FROM system_log 
        ORDER BY log_time DESC
        """)
        logs = cursor.fetchall()
        
        # 写入CSV文件
        with open(file_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            # 写入表头
            writer.writerow(['时间', '类型', '内容'])
            # 写入数据
            writer.writerows(logs)

        self.db_manager.log_system_event("INFO",f"管理员导出日志到{file_path}")
            
        cursor.close()
        conn.close()
        
        QMessageBox.information(self, "导出成功", f"日志已导出到 {file_path}")
        
    def change_password(self):
        """修改密码"""
        old_password = self.old_password_edit.text()
        new_password = self.new_password_edit.text()
        confirm_password = self.confirm_password_edit.text()
        
        if not old_password or not new_password or not confirm_password:
            QMessageBox.warning(self, "警告", "所有字段都必须填写")
            return
            
        if new_password != confirm_password:
            QMessageBox.warning(self, "警告", "新密码和确认密码不一致")
            return
            
        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()
        
        # 验证原密码
        cursor.execute("SELECT * FROM admin WHERE admin_id=? AND password=?", (self.admin_id, old_password))
        admin = cursor.fetchone()
        
        if not admin:
            QMessageBox.warning(self, "错误", "原密码错误")
            cursor.close()
            conn.close()
            return
            
        # 更新密码
        cursor.execute("UPDATE admin SET password=? WHERE admin_id=?", (new_password, self.admin_id))
        
        # 记录操作日志
        cursor.execute('''
        INSERT INTO system_log 
        (log_type, log_time, log_content)
        VALUES (?, ?, ?)
        ''', ("INFO", datetime.now().strftime('%Y-%m-%d %H:%M:%S'), f"管理员 {self.admin_id} 修改了密码"))

        conn.commit()

        self.db_manager.log_system_event("INFO",f"管理员 {self.admin_id} 修改了密码")
        cursor.close()
        conn.close()

        QMessageBox.information(self, "提示", "密码修改成功")
        
        # 清空输入框
        self.old_password_edit.clear()
        self.new_password_edit.clear()
        self.confirm_password_edit.clear()
        
    def logout(self):
        """退出登录"""
        reply = QMessageBox.question(
            self,
            "确认", 
            "确定要退出登录吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.close()

    def open_detection_interface(self):
        """打开检测界面"""
        try:
            # 创建检测界面实例
            self.detection_ui = Gui(model_dir)
            
            # 设置当前用户ID为管理员ID
            self.detection_ui.current_user_id = self.admin_id
            
            # 记录管理员进入检测界面的日志
            self.db_manager.log_system_event("INFO", f"管理员 {self.admin_id} 进入检测界面")
            
            # 显示检测界面
            self.detection_ui.show()
            
            # 不关闭管理员界面，允许管理员返回
            # self.close()
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"打开检测界面失败: {str(e)}")
            self.db_manager.log_system_event("ERROR", f"管理员 {self.admin_id} 打开检测界面失败: {str(e)}")

class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super(AddUserDialog, self).__init__(parent)
        self.setWindowTitle("添加用户")
        self.setGeometry(300, 300, 1200, 800)
        self.db_manager = DBManager()

        # 创建布局
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 创建输入框
        username_layout = QHBoxLayout()
        username_label = QLabel("用户名:")
        self.username_edit = QLineEdit()
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_edit)
        layout.addLayout(username_layout)
        
        password_layout = QHBoxLayout()
        password_label = QLabel("密码:")
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_edit)
        layout.addLayout(password_layout)
        
        confirm_layout = QHBoxLayout()
        confirm_label = QLabel("确认密码:")
        self.confirm_edit = QLineEdit()
        self.confirm_edit.setEchoMode(QLineEdit.Password)
        confirm_layout.addWidget(confirm_label)
        confirm_layout.addWidget(self.confirm_edit)
        layout.addLayout(confirm_layout)
        
        # 创建按钮
        button_layout = QHBoxLayout()
        save_button = QPushButton("保存")
        cancel_button = QPushButton("取消")
        
        save_button.clicked.connect(self.save_user)
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
    def save_user(self):
        """保存用户"""
        user_id = self.username_edit.text()
        password = self.password_edit.text()
        confirm = self.confirm_edit.text()
        
        if not user_id or not password or not confirm:
            QMessageBox.warning(self, "警告", "<font size=12>所有字段都必须填写</font>")
            return
            
        if password != confirm:
            QMessageBox.warning(self, "警告", "<font size=12>密码和确认密码不一致</font>")
            return
            
        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()
        
        # 检查用户名是否已存在
        cursor.execute("SELECT * FROM user WHERE user_id=?", (user_id,))
        if cursor.fetchone():
            QMessageBox.warning(self, "错误", "<font size=12>用户名已存在</font>")
            cursor.close()
            conn.close()
            return
            
        # 添加用户
        cursor.execute('''
        INSERT INTO user (user_id, password, create_time, status)
        VALUES (?, ?, ?, ?)
        ''', (user_id, password, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 1))
        
        # 记录操作日志
        cursor.execute('''
        INSERT INTO user_management_log 
        (admin_id, user_id, operation_type, operation_time, operation_desc)
        VALUES (?, ?, ?, ?, ?)
        ''', (self.parent().admin_id, user_id, "添加用户", datetime.now().strftime('%Y-%m-%d %H:%M:%S'), f"管理员添加了用户 {user_id}"))

        conn.commit()
        self.db_manager.log_system_event("INFO",f"管理员添加了用户 {user_id}")

        cursor.close()
        conn.close()

        QMessageBox.information(self, "成功", "<font size=12>用户添加成功</font>")
        self.accept()