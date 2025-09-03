import _sqlite3
import time
from datetime import datetime


class DBManager:
    def __init__(self, db_path="fruit.db"):
        self.db_path = db_path

    def get_connection(self):
        return _sqlite3.connect(self.db_path)

    def log_system_event(self, log_type, log_content):
        """记录系统日志"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
            INSERT INTO system_log (log_type, log_time, log_content)
            VALUES (?, ?, ?)
            ''', (log_type, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), log_content))

            conn.commit()
        except Exception as e:
            print(f"记录系统日志时出错: {str(e)}")
        finally:
            conn.close()

    def init_admin_tables(self):
        """初始化管理员相关的数据表"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 创建管理员表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            admin_id TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            name TEXT,
            create_time TIMESTAMP,
            last_login TIMESTAMP,
            status INTEGER DEFAULT 1
        )
        ''')

        # 创建用户管理日志表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_management_log (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id TEXT,
            user_id TEXT,
            operation_type TEXT,
            operation_time TIMESTAMP,
            operation_desc TEXT,
            FOREIGN KEY (admin_id) REFERENCES admin(admin_id),
            FOREIGN KEY (user_id) REFERENCES user(user_id)
        )
        ''')

        # 创建系统日志表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_log (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_type TEXT,
            log_time TIMESTAMP,
            log_content TEXT    
        )
        ''')

        # 检查是否存在默认管理员，如果不存在则创建
        cursor.execute("SELECT COUNT(*) FROM admin")
        if cursor.fetchone()[0] == 0:
            # 创建默认管理员账号
            cursor.execute('''
            INSERT INTO admin (admin_id, password, name, create_time)
            VALUES (?, ?, ?, ?)
            ''', ('admin', 'admin123', '系统管理员', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

        conn.commit()
        conn.close()

     # 在 DBManager 类中添加或修改初始化用户表的方法
    def init_user_table(self):
        """初始化用户表"""
        conn = self.get_connection()
        cursor = conn.cursor()
    
        try:
             # 创建用户表（如果不存在）
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                user_id TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                create_time TIMESTAMP,
                last_login TIMESTAMP,
                status INTEGER DEFAULT 1
            )
            ''')
        
            conn.commit()
        except Exception as e:
            print(f"初始化用户表时出错: {str(e)}")
            conn.rollback()
        finally:
            conn.close()

    def init_detection_tables(self):
        """初始化检测结果相关的数据表"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            #cursor.execute("DROP TABLE IF EXISTS object_detail")
            #cursor.execute("DROP TABLE IF EXISTS results")
            # 创建检测结果表
            cursor.execute('''
            CREATE TABLE results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                detect_time TEXT,
                total_objects INTEGER,
                save_path TEXT
            )
            ''')

            # 创建目标详情表
            cursor.execute('''
            CREATE TABLE object_detail (
                detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
                result_id INTEGER,
                object_class TEXT,
                confidence REAL,
                x1 REAL,
                y1 REAL,
                x2 REAL,
                y2 REAL,
                FOREIGN KEY (result_id) REFERENCES results(result_id)
            )
            ''')

            conn.commit()
            print("数据库表创建成功")
        except Exception as e:
            print(f"创建数据库表时出错: {str(e)}")
            conn.rollback()
        finally:
            conn.close()

    def save_detection_result(self, user_id, total_objects,
                              save_path, detection_objects):
        """保存检测结果到数据库"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            # 确保数据类型正确
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            total_objects = int(total_objects) if total_objects is not None else 0

            # 插入检测结果主表
            main_query = '''
            INSERT INTO results 
            (user_id,  detect_time, total_objects,  save_path)
            VALUES (?, ?, ?, ?)
            '''
            main_params = (str(user_id),  current_time, total_objects,
                            str(save_path))

            cursor.execute(main_query, main_params)
            result_id = cursor.lastrowid

            # 插入目标详情
            for obj in detection_objects:

                confidence = float(obj['confidence'])
                bbox = [float(x) for x in obj['bbox']]

                cursor.execute('''
                INSERT INTO object_detail 
                (result_id, object_class, confidence, x1, y1, x2, y2)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (result_id, str(obj['class']), confidence,
                    bbox[0], bbox[1], bbox[2], bbox[3]))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            return False
        finally:
            conn.close()