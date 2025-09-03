import os
import sys
import shutil
import warnings
import torch
import threading
import os.path as osp
from openai import OpenAI
from PyQt5.QtGui import *
from pathlib import Path
from PyQt5 import QtCore, QtGui
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog
import os
from ultralytics import YOLO
import sys
from PyQt5.QtCore import QTimer, Qt
import cv2
import numpy as np
import time
import detect_tools as tools

import _sqlite3
from PyQt5.QtWidgets import *
from login import Ui_MainWindow
from register import Ui_RegWindow
from forget_password import Ui_Forget_pw_Window
from ui import Ui_Gui_Window
from translate import Ui_Translate_Window
from db_utils import DBManager
from data_analyse import DataAnalyzer
from datetime import datetime, timedelta

FILE = Path(__file__).resolve()
ROOT = FILE.parents[0]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))  # add ROOT to PATH
ROOT = Path(os.path.relpath(ROOT, Path.cwd()))  # relative



#主界面
class Window(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(Window, self).__init__()
        self.ui_login = None
        self.setupUi(self)
        # 添加管理员入口按钮
        self.admin_button = QPushButton("管理员入口", self)
        self.admin_button.setGeometry(420, 570, 261, 41)
        font = QtGui.QFont()
        font.setFamily("Agency FB")
        font.setPointSize(18)
        font.setBold(True)
        font.setWeight(75)
        self.admin_button.setFont(font)
        self.admin_button.clicked.connect(self.open_admin_login)

        self.lineEdit_2.setEchoMode(QLineEdit.Password)  # 默认隐藏密码
        self.lineEdit_2.mousePressEvent = self.password_vis
        
    def password_vis(self, event):
        if self.lineEdit_2.echoMode() == QLineEdit.Password:
            self.lineEdit_2.setEchoMode(QLineEdit.Normal)
        else:
            self.lineEdit_2.setEchoMode(QLineEdit.Password)

        QLineEdit.mousePressEvent(self.lineEdit_2, event)

    def open_admin_login(self):
        #打开管理员界面
        from admin_login import AdminLoginWindow
        self.admin_login = AdminLoginWindow(self)
        self.admin_login.show()

    def Login(self):
        # 连接数据库
        conn = _sqlite3.connect("fruit.db")
        cursor = conn.cursor()
        user_id = self.lineEdit.text()  # 获取账号
        password = self.lineEdit_2.text()  # 获取密码
        cursor.execute("select status from user where user_id=? and password=?", (user_id, password))
        # 获取数据
        status = cursor.fetchone()
        # 账号和密码不为空时候，判断用户状态
        if user_id and password:
            if status and status[0] == 1:
                cursor.execute("UPDATE user SET last_login=? WHERE user_id=?",
                              (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id))
                conn.commit()

                self.ui_login = Gui(model_dir)
                self.ui_login.current_user_id = user_id
                self.ui_login.show()
                self.close()

                #记录登录成功日志
                db_manager = DBManager()
                db_manager.log_system_event("INFO", f"用户 {user_id} 登录成功")
            elif status and status[0] == 0:
                QMessageBox.warning(None, "警告", "<font size=12>您的用户已被禁用！</font>", QMessageBox.Ok)
                # 记录登录失败日志
                db_manager = DBManager()
                db_manager.log_system_event("WARNING", f"用户 {user_id} 登录失败：用户已被禁用")
            else:
                QMessageBox.warning(None, "警告", "<font size=12>用户名或密码错误！</font>", QMessageBox.Ok)
                # 记录登录失败日志
                db_manager = DBManager()
                db_manager.log_system_event("WARNING", f"用户 {user_id} 登录失败：用户名或密码错误")
        else:
            QMessageBox.warning(None, "警告", "<font size=12>请输入用户名和密码！</font>", QMessageBox.Ok)
        cursor.close()
        conn.close()


# 注册界面
class Register(QMainWindow, Ui_RegWindow):
    def __init__(self, parent=None):
        super(Register, self).__init__(parent)
        self.admin_id = None
        self.setupUi(self)

    def Open(self):
        self.show()

    def Register(self):
        conn = _sqlite3.connect('fruit.db')
        cursor = conn.cursor()
        user_id = self.lineEdit.text()
        password = self.lineEdit_2.text()
        confirm = self.lineEdit_3.text()

        if password == confirm and password and user_id:
            if self.id_exist():
                QMessageBox.warning(self, "警告", "<font size=12>用户已存在！</font>", QMessageBox.Ok)
            else:
                #用户注册
                cursor.execute('''
                INSERT INTO user (user_id, password, create_time, status)
                VALUES (?, ?, ?, ?)
                ''', (user_id, password, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 1))
                # 记录操作日志
                cursor.execute('''
                INSERT INTO user_management_log 
                (admin_id, user_id, operation_type, operation_time, operation_desc)
                VALUES (?, ?, ?, ?, ?)
                ''', (self.admin_id, user_id, "用户注册", datetime.now().strftime('%Y-%m-%d %H:%M:%S'), f"{user_id}注册成功！ "))

                QMessageBox.information(self, "提醒", "<font size=12>注册成功！</font>", QMessageBox.Ok)
                self.close()

        elif password != confirm:
            QMessageBox.warning(self, "警告", "<font size=12>密码不一致，请重新输入密码</font>", QMessageBox.Ok)
        else:
            QMessageBox.warning(self, "警告", "<font size=12>输入错误！</font>", QMessageBox.Ok)

        conn.commit()
        cursor.close()
        conn.close()

    def id_exist(self):
        conn = _sqlite3.connect('fruit.db')
        cursor = conn.cursor()
        user_id = self.lineEdit.text()

        sql = 'select * from user where user_id = ?'
        cursor.execute(sql, (user_id,))

        data = cursor.fetchall()
        cursor.close()
        conn.close()

        if data :
            return True
        else :
            return False


#忘记密码界面
class Forget_pw(QMainWindow, Ui_Forget_pw_Window):
    def __init__(self):
        super(Forget_pw, self).__init__()
        self.setupUi(self)

    def Open(self):
        self.show()

    def Back(self):
        conn = _sqlite3.connect('fruit.db')
        cursor = conn.cursor()
        user_id = self.lineEdit.text()
        password = self.lineEdit_2.text()
        confirm = self.lineEdit_3.text()

        if password == confirm and password and user_id:
            if self.id_exist(user_id):
                sql = 'update user set password=? where user_id=?'
                cursor.execute(sql, (password, user_id))
                QMessageBox.information(self, "提醒", "<font size=12>密码重置成功！</font>", QMessageBox.Ok)
                self.close()
            else:
                QMessageBox.warning(self, "警告", "<font size=12>用户不存在！</font>", QMessageBox.Ok)
        elif password != confirm:
            QMessageBox.warning(self, "警告", "<font size=12>密码不一致，请重新输入密码！</font>", QMessageBox.Ok)
        else:
            QMessageBox.warning(self, "警告", "<font size=10>输入错误！</font>", QMessageBox.Ok)
        conn.commit()
        cursor.close()
        conn.close()

    def id_exist(self,user_id):
        conn = _sqlite3.connect('fruit.db')
        cursor = conn.cursor()
        user_id = self.lineEdit.text()

        sql = 'select * from user where user_id = ?'
        cursor.execute(sql,(user_id,))

        data = cursor.fetchall()
        cursor.close()
        conn.close()

        if data :
            return True
        else :
            return False

class Gui(QMainWindow, Ui_Gui_Window):
    def __init__(self, model_path):
        super(Gui, self).__init__()
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.stop = False
        self.file_path = ""
        # 图片读取进程
        self.output_size = 640
        self.img2predict = ""
        # 更新视频图像
        self.timer_camera = QTimer()
        self.cap = None
        self.is_camera_open = False
        self.stopEvent = threading.Event()
        # 加载检测模型
        self.model = YOLO(model_path, task='detect')
        self.model(np.zeros((48, 48, 3)))  # 预先加载推理模型

        self.ui_deepseek = None

        self.db_manager = DBManager()
        self.current_user_id = None

        self.setupUi(self)
        self.pushButton.clicked.connect(self.upload_img)
        self.pushButton_2.clicked.connect(self.open_mp4)
        self.pushButton_3.clicked.connect(self.open_cam)
        self.pushButton_4.clicked.connect(self.stop_vid)
        self.pushButton_4.setEnabled(False)
        self.pushButton_5.clicked.connect(self.save_img)
        self.pushButton_5.clicked.connect(self.save_detection_to_db)
        self.pushButton_6.clicked.connect(self.open_deepseek)
        self.pushButton_7.clicked.connect(self.open_data_analyzer)
        self.pushButton_8.clicked.connect(self.system_out)
        self.comboBox.activated.connect(self.combox_change)

    def system_out(self):
        reply = QMessageBox.question(
             self,
        "确认",
        "确定要退出登录吗？",
        QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
          self.close()

    def open_data_analyzer(self):
        analyzer = DataAnalyzer("fruit.db")
        analyzer.exec_()
        self.db_manager.log_system_event("INFO", f" {self.current_user_id} 查看了数据分析图")

    def save_detection_to_db(self):
        #保存检测结果到数据库
        if not self.current_user_id:
            QMessageBox.warning(self, "警告", "用户未登录！")
            return False

        try:
            if not isinstance(self.save_path, str):
                save_path = str(self.save_path)
            #识别对象数据
            detection_objects = []
            for box, cls, conf in zip(self.results.boxes.xyxy, self.results.boxes.cls, self.results.boxes.conf):
                # 转换数据类型
                box = box.cpu().numpy() if hasattr(box, 'cpu') else box
                cls = int(cls.item() if hasattr(cls, 'item') else cls)
                conf = float(conf.item() if hasattr(conf, 'item') else conf)
                obj_data = {
                    'class': str(self.results.names[cls]),
                    'confidence': conf,
                    'bbox': box.tolist()
                }
                detection_objects.append(obj_data)

            # 保存到数据库
            success = self.db_manager.save_detection_result(
                user_id=str(self.current_user_id),
                total_objects=len(detection_objects),
                save_path=str(self.save_path),
                detection_objects=detection_objects
            )
            if success:
                self.db_manager.log_system_event("INFO",f"用户 {self.current_user_id} 成功保存识别结果到数据库")
                QMessageBox.information(self, "提示", "<font size=12>识别结果已保存到数据库！</font>")
            else:
                self.db_manager.log_system_event("ERROR", f"用户 {self.current_user_id} 保存识别结果到数据库失败")
                QMessageBox.warning(self, "警告", "<font size=12>保存识别结果失败！</font>")
            return success
        except Exception as e:
            QMessageBox.warning(self, "警告", f"处理识别结果时出错: {str(e)}")
            return False

    def upload_img(self):
        #上传图片
        self.comboBox.setDisabled(False)
        self.pushButton_4.setEnabled(False)
        fileName, fileType = QFileDialog.getOpenFileName(self, 'Choose file', '', '*.jpg *.png *.tif *.jpeg')
        if fileName:
            self.db_manager.log_system_event("INFO", f"用户 {self.current_user_id} 开始新的识别操作")
            self.file_path = fileName
            #图片识别与检测
            org_path = self.file_path
            # 目标检测
            t1 = time.time()
            results = self.model(org_path)[0]
            self.db_manager.log_system_event("INFO", f"用户 {self.current_user_id} 完成图片识别与检测")
            names = results.names
            t2 = time.time()
            self.label_6.setText('{:.3f} s'.format(t2 - t1))
            now_img = results.plot()
            self.resize_scale = self.output_size / now_img.shape[0] #计算放缩比例
            im0 = cv2.resize(now_img, (0, 0), fx=self.resize_scale, fy=self.resize_scale)
            cv2.imwrite("images/tmp/single_result.jpg", im0) #保存临时图像
            self.label_3.setScaledContents(True)
            self.label_3.setPixmap(QPixmap("images/tmp/single_result.jpg"))

            location_list = results.boxes.xyxy.tolist()
            location_list = [list(map(int, e)) for e in location_list]
            cls_list = results.boxes.cls.tolist()
            cls_list = [int(i) for i in cls_list]
            conf_list = results.boxes.conf.tolist()
            conf_list = ['%.2f %%' % (each * 100) for each in conf_list]

            total_nums = len(location_list)
            self.label_11.setText(str(total_nums))

            choose_list = ['全部']
            target_names = [names[id] + '_' + str(index) for index, id in enumerate(cls_list)]
            choose_list = choose_list + target_names
            self.comboBox.clear()
            self.comboBox.addItems(choose_list)

            self.results = results
            self.names = names
            self.cls_list = cls_list
            self.conf_list = conf_list
            self.location_list = location_list

            if total_nums >= 1:
                self.label_16.setText(names[cls_list[0]])
                self.label_15.setText(str(conf_list[0]))
                # 设置坐标位置值
                self.label_13.setText(str(location_list[0][0]))
                self.label_19.setText(str(location_list[0][1]))
                self.label_21.setText(str(location_list[0][2]))
                self.label_23.setText(str(location_list[0][3]))
            else:
                self.label_16.setText(' ')
                self.label_15.setText(' ')
                self.label_13.setText(' ')
                self.label_19.setText(' ')
                self.label_21.setText(' ')
                self.label_23.setText(' ')

    def combox_change(self):
        com_text = self.comboBox.currentText()
        if com_text == '全部':
            cur_box = self.location_list
            cur_img = self.results.plot()
            self.label_16.setText(self.names[self.cls_list[0]])
            self.label_15.setText(str(self.conf_list[0]))
        else:
            index = int(com_text.split('_')[-1])
            cur_box = [self.location_list[index]]
            cur_img = self.results[index].plot()
            self.label_16.setText(self.names[self.cls_list[index]])
            self.label_15.setText(str(self.conf_list[index]))

        # 设置坐标位置值
        self.label_13.setText(str(cur_box[0][0]))
        self.label_19.setText(str(cur_box[0][1]))
        self.label_21.setText(str(cur_box[0][2]))
        self.label_23.setText(str(cur_box[0][3]))

        resize_cvimg = cv2.resize(cur_img, (0, 0), fx=self.resize_scale, fy=self.resize_scale)
        pix_img = tools.cvimg_to_qpiximg(resize_cvimg)
        self.label_3.clear()
        self.label_3.setScaledContents(True)
        self.label_3.setPixmap(pix_img)
        self.label_3.setAlignment(Qt.AlignCenter)

    def get_video_path(self):
        file_path, _ = QFileDialog.getOpenFileName(None, '打开视频', './', "Image files (*.avi *.mp4)")
        if not file_path:
            return None
        self.org_path = file_path
        return file_path

    def video_start(self):
        # 定时器开启，每隔一段时间，读取一帧
        self.timer_camera.start(1)
        self.timer_camera.timeout.connect(self.open_frame)


    def open_frame(self):
        #从摄像头捕获一帧
        ret, now_img = self.cap.read()
        #判断读帧是否成功
        if ret:
            #开始识别检测
            t1 = time.time()
            results = self.model(now_img)[0]
            names = results.names
            t2 = time.time()
            self.label_6.setText('{:.3f} s'.format(t2 - t1))
            now_img = results.plot()
            self.resize_scale = self.output_size / now_img.shape[0]
            im0 = cv2.resize(now_img, (0, 0), fx=self.resize_scale, fy=self.resize_scale)
            cv2.imwrite("images/tmp/single_result_vid.jpg", im0)
            self.label_3.setScaledContents(True)
            self.label_3.setPixmap(QPixmap("images/tmp/single_result_vid.jpg"))


            location_list = results.boxes.xyxy.tolist()
            location_list = [list(map(int, e)) for e in location_list]
            cls_list = results.boxes.cls.tolist()
            cls_list = [int(i) for i in cls_list]
            conf_list = results.boxes.conf.tolist()
            conf_list = ['%.2f %%' % (each * 100) for each in conf_list]

            total_nums = len(location_list)
            self.label_11.setText(str(total_nums))

            choose_list = ['全部']
            target_names = [names[id] + '_' + str(index) for index, id in enumerate(cls_list)]
            choose_list = choose_list + target_names
            self.comboBox.clear()
            self.comboBox.addItems(choose_list)

            self.results = results
            self.names = names
            self.cls_list = cls_list
            self.conf_list = conf_list
            self.location_list = location_list

            if total_nums >= 1:
                self.label_16.setText(names[cls_list[0]])
                self.label_15.setText(str(conf_list[0]))
                #   默认显示第一个目标框坐标
                #   设置坐标位置值
                self.label_13.setText(str(location_list[0][0]))
                self.label_19.setText(str(location_list[0][1]))
                self.label_21.setText(str(location_list[0][2]))
                self.label_23.setText(str(location_list[0][3]))
            else:
                self.label_16.setText(' ')
                self.label_15.setText(' ')
                self.label_13.setText(' ')
                self.label_19.setText(' ')
                self.label_21.setText(' ')
                self.label_23.setText(' ')
        else:
            self.cap.release()
            self.timer_camera.stop()

    def open_cam(self):
        #开启摄像头检测事件
        self.pushButton.setEnabled(False)
        self.pushButton_2.setEnabled(False)
        self.pushButton_3.setEnabled(False)
        self.pushButton_4.setEnabled(True)
        self.comboBox.clear()
        self.comboBox.setDisabled(True)

        self.is_camera_open = not self.is_camera_open
        if self.is_camera_open:
            print('摄像头开启')
            self.db_manager.log_system_event("INFO", f"用户 {self.current_user_id} 打开了摄像头")
            self.cap = cv2.VideoCapture(0)
            self.video_start()
        else:
            print('摄像头未开启')
            self.label_3.setText('')
            if self.cap:
                self.cap.release()
                cv2.destroyAllWindows()
            self.label_3.clear()

    def open_mp4(self):
        #开启视频文件检测事件
        self.pushButton.setEnabled(False)
        self.pushButton_2.setEnabled(False)
        self.pushButton_3.setEnabled(False)
        self.pushButton_4.setEnabled(True)
        self.comboBox.clear()
        self.comboBox.setDisabled(True)

        if self.is_camera_open:
            self.is_camera_open = False
            print('摄像头未开启')

        video_path = self.get_video_path()
        if not video_path:
            return None
        self.cap = cv2.VideoCapture(video_path)
        self.video_start()

    def save_img(self):
        #保存图片至本地
        self.pushButton.setEnabled(True)
        self.pushButton_2.setEnabled(True)
        self.pushButton_3.setEnabled(True)
        self.pushButton_4.setEnabled(False)
        self.pushButton_5.setEnabled(True)
        pixmap = self.label_3.pixmap()
        save_path = "images/results/" + time.strftime("%Y%m%d-%H%M%S") + ".jpg"
        self.save_path = save_path
        if pixmap:
            pixmap.save(save_path)
            self.db_manager.log_system_event("INFO", f"用户 {self.current_user_id} 成功保存检测结结果")
            QMessageBox.information(self, "提示", "<font size=12>图片保存成功！</font>", QMessageBox.Ok)
        else:
            self.db_manager.log_system_event("ERROR", f"用户 {self.current_user_id} 保存检测结结果失败")
            QMessageBox.information(self, "提示", "<font size=12>没有图片可保存！</font>", QMessageBox.Ok)

    def stop_vid(self):
        #关闭摄像头或视频
        self.stopEvent.set()
        self.pushButton.setEnabled(True)
        self.pushButton_2.setEnabled(True)
        self.pushButton_3.setEnabled(True)
        self.pushButton_4.setEnabled(False)
        self.pushButton_5.setEnabled(False)
        if self.cap:
            self.cap.release()

    def open_deepseek(self):
        self.ui_deepseek = QuestionAndAnswer()
        self.ui_deepseek.show()

    def Open(self):
        self.show()

class QuestionAndAnswer(QMainWindow, Ui_Translate_Window):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self.ask_question)

        self.chat_history = []

    def ask_question(self):
        question = self.lineEdit.text()
        if not question.strip():
            QMessageBox.warning(self, "警告", "请输入问题")
            return
            
        # 显示加载中提示
        current_text = self.textEdit.toPlainText()
        if current_text:
            current_text += "\n\n"
        self.textEdit.setText(current_text + "问题：" + question + "\n\n正在思考中，请稍候...")
        QApplication.processEvents()
        

        try:    
            answer = self.get_answer_from_deepseek(question)

            current_text = self.textEdit.toPlainText()

            if "正在思考中，请稍候..." in current_text:
                current_text = current_text.replace("\n正在思考中，请稍候...", "")

            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            new_content = f"{current_text}\n回答：{answer}\n\n时间：{timestamp}\n{'='*50}"
            self.textEdit.setText(new_content)

            cursor = self.textEdit.textCursor()
            cursor.movePosition(QtGui.QTextCursor.End)
            self.textEdit.setTextCursor(cursor)
        except Exception as e:
            error_msg = f"获取回答时出错: {str(e)}"
            current_text = self.textEdit.toPlainText()
            if "正在思考中，请稍候..." in current_text:
                current_text = current_text.replace("\n正在思考中，请稍候...", f"\n{error_msg}")
            self.textEdit.setText(current_text)
            

        self.lineEdit.clear()

    def get_answer_from_deepseek(self, question):
        client = OpenAI(api_key="sk-64765d502fb34866ac13b013b75315ba",
                        base_url="https://api.deepseek.com")
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "user", "content": question},
            ],
            stream=False
        )
        return response.choices[0].message.content


if __name__ == "__main__":
    model_dir = 'runs/detect/train/weights/best.pt'

    #   解决2K等高分辨率屏幕不匹配或自适应问题，导致部分控件显示不完全
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    #   初始化
    app = QApplication(sys.argv)
    main = Window()

    #   建立数据库
    #db = DBManager()
    #db.init_user_table()
    #db.init_admin_tables()


    register = Register()

    forget_pw = Forget_pw()

    #   注册
    main.pushButton.clicked.connect(register.Open)
    register.pushButton.clicked.connect(register.Register)

    #   忘记密码
    main.pushButton_2.clicked.connect(forget_pw.Open)
    forget_pw.pushButton.clicked.connect(forget_pw.Back)

    #   登录
    main.pushButton_3.clicked.connect(main.Login)

    main.show()

    sys.exit(app.exec_())