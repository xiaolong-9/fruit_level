import pandas as pd
import matplotlib.pyplot as plt
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QWidget, QGridLayout, QGroupBox, QLabel
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import sqlite3
from datetime import datetime, timedelta

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

class DataAnalyzer(QDialog):
    def __init__(self, db_path):
        super(DataAnalyzer, self).__init__()
        self.db_path = db_path
        self.setWindowTitle("数据分析")
        self.setGeometry(100, 100, 1400, 1200)

        # 创建布局
        layout = QVBoxLayout()
        self.setLayout(layout)

        # 创建选项卡
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)

        # 添加各个分析页面
        tab_widget.addTab(self.create_overview_tab(), "概览")
        tab_widget.addTab(self.create_trend_tab(), "趋势分析")
        tab_widget.addTab(self.create_class_tab(), "类别分析")

    def create_overview_tab(self):
        """创建概览页面"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # 创建网格布局用于放置统计卡片
        grid_layout = QGridLayout()
        layout.addLayout(grid_layout)

        # 获取基本统计数据
        conn = sqlite3.connect(self.db_path)

        # 基本统计卡片
        basic_stats = pd.read_sql_query("""
            SELECT 
                COUNT(*) as total_detections,
                SUM(total_objects) as total_objects
            FROM results
        """, conn)

        basic_card = QGroupBox("识别统计")
        basic_layout = QVBoxLayout()
        basic_card.setLayout(basic_layout)

        total_detections = basic_stats['total_detections'].iloc[0]
        total_objects = basic_stats['total_objects'].iloc[0]

        basic_layout.addWidget(QLabel(f"总识别次数: {total_detections:,}"))
        basic_layout.addWidget(QLabel(f"总识别目标: {total_objects:,}"))

        # 用户活跃度卡片
        user_stats = pd.read_sql_query("""
            SELECT 
                COUNT(DISTINCT user_id) as total_users,
                COUNT(DISTINCT CASE WHEN last_login > datetime('now', '-30 days') THEN user_id END) as active_users
            FROM user
        """, conn)

        user_card = QGroupBox("用户活跃度")
        user_layout = QVBoxLayout()
        user_card.setLayout(user_layout)

        total_users = user_stats['total_users'].iloc[0]
        active_users = user_stats['active_users'].iloc[0]
        active_rate = (active_users / total_users * 100) if total_users > 0 else 0

        user_layout.addWidget(QLabel(f"总用户数: {total_users:,}"))
        user_layout.addWidget(QLabel(f"活跃用户数: {active_users:,}"))
        user_layout.addWidget(QLabel(f"用户活跃率: {active_rate:.1f}%"))

        # 对象分布卡片
        object_stats = pd.read_sql_query("""
            SELECT 
                object_class,
                COUNT(*) as class_count,
                AVG(confidence) as avg_confidence
            FROM object_detail
            GROUP BY object_class
            ORDER BY class_count DESC
        """, conn)

        object_card = QGroupBox("对象分布")
        object_layout = QVBoxLayout()
        object_card.setLayout(object_layout)

        total_objects_by_class = object_stats['class_count'].sum()
        for _, row in object_stats.iterrows():
            percentage = (row['class_count'] / total_objects_by_class * 100)
            object_layout.addWidget(QLabel(
                f"{row['object_class']}: {row['class_count']:,} ({percentage:.1f}%) - 置信度: {row['avg_confidence']:.2f}"
            ))

        # 将卡片添加到网格布局
        grid_layout.addWidget(basic_card, 0, 0)
        grid_layout.addWidget(user_card, 0, 1)
        grid_layout.addWidget(object_card, 1, 0)

        # 创建图表网格布局
        charts_grid = QGridLayout()
        layout.addLayout(charts_grid)

        # 添加趋势图
        trend_fig = plt.figure(figsize=(12, 4))
        trend_ax = trend_fig.add_subplot(111)

        # 获取最近7天的数据
        daily_stats = pd.read_sql_query("""
            SELECT 
                date(detect_time) as date,
                COUNT(*) as daily_detections,
                SUM(total_objects) as daily_objects
            FROM results
            WHERE detect_time >= datetime('now', '-7 days')
            GROUP BY date(detect_time)
            ORDER BY date
        """, conn)

        if not daily_stats.empty:
            dates = daily_stats['date']
            detections = daily_stats['daily_detections']
            objects = daily_stats['daily_objects']

            trend_ax.plot(dates, detections, marker='o', label='识别次数')
            trend_ax.plot(dates, objects, marker='s', label='识别目标')

            trend_ax.set_title('近7天识别趋势', fontsize=12)
            trend_ax.set_xlabel('日期')
            trend_ax.set_ylabel('数量')
            trend_ax.legend()
            plt.xticks(rotation=45)
            plt.tight_layout()

            trend_canvas = FigureCanvas(trend_fig)
            charts_grid.addWidget(trend_canvas, 0, 0)

        # 添加用户活跃度图表
        activity_fig = plt.figure(figsize=(12, 4))
        activity_ax = activity_fig.add_subplot(111)

        # 获取用户检测统计
        user_detection_stats = pd.read_sql_query("""
            SELECT 
                u.user_id,
                COUNT(d.result_id) as detection_count
            FROM user u
            LEFT JOIN results d ON u.user_id = d.user_id
            GROUP BY u.user_id
            ORDER BY detection_count DESC
            LIMIT 5
        """, conn)

        if not user_detection_stats.empty:
            users = user_detection_stats['user_id']
            counts = user_detection_stats['detection_count']

            activity_ax.bar(users, counts)
            activity_ax.set_title('用户识别活跃度 (TOP 5)', fontsize=12)
            activity_ax.set_xlabel('用户ID')
            plt.xticks(rotation=45)
            plt.tight_layout()

            activity_canvas = FigureCanvas(activity_fig)
            charts_grid.addWidget(activity_canvas, 0, 1)

        # 添加对象分布饼图
        pie_fig = plt.figure(figsize=(8, 6))
        pie_ax = pie_fig.add_subplot(111)

        if not object_stats.empty:
            classes = object_stats['object_class']
            counts = object_stats['class_count']

            pie_ax.pie(counts, labels=classes, autopct='%1.1f%%')
            pie_ax.set_title('对象类型分布', fontsize=12)
            plt.tight_layout()

            pie_canvas = FigureCanvas(pie_fig)
            charts_grid.addWidget(pie_canvas, 1, 0)

        conn.close()
        return widget

    def create_trend_tab(self):
        """创建趋势分析页面"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # 获取最近30天的数据
        conn = sqlite3.connect(self.db_path)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)

        df = pd.read_sql_query("""
            SELECT 
                date(detect_time) as date,
                COUNT(*) as count,
                SUM(total_objects) as objects
            FROM results
            WHERE detect_time BETWEEN ? AND ?
            GROUP BY date(detect_time)
            ORDER BY date
        """, conn, params=[start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')])

        # 创建图表
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(df['date'], df['count'], marker='o')
        ax.set_title('每日识别次数趋势')
        ax.set_xlabel('日期')
        ax.set_ylabel('识别次数')
        plt.xticks(rotation=45)

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)

        conn.close()
        return widget

    def create_class_tab(self):
        """创建类别分析页面"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # 获取各类别的统计数据
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("""
            SELECT 
                object_class,
                COUNT(*) as count
            FROM object_detail
            GROUP BY object_class
            ORDER BY count DESC
        """, conn)

        # 创建图表
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.bar(df['object_class'], df['count'])
        ax.set_title('各类别识别数量')
        ax.set_xlabel('类别')
        ax.set_ylabel('数量')
        plt.xticks(rotation=45)

        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)

        conn.close()
        return widget

