from app import app
from models import db, Building
import sqlite3
import os

# 使用SQLAlchemy执行迁移
with app.app_context():
    try:
        # 对于SQLite，我们需要手动添加列
        # 因为SQLite不支持ALTER TABLE ADD COLUMN的某些情况
        conn = sqlite3.connect('instance/dormitory_management.db')
        cursor = conn.cursor()
        
        # 检查列是否已存在
        cursor.execute("PRAGMA table_info(building)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # 添加address列（如果不存在）
        if 'address' not in columns:
            cursor.execute("ALTER TABLE building ADD COLUMN address TEXT")
            print("添加address列成功")
        
        # 添加phone列（如果不存在）
        if 'phone' not in columns:
            cursor.execute("ALTER TABLE building ADD COLUMN phone TEXT")
            print("添加phone列成功")
        
        conn.commit()
        conn.close()
        print("数据库更新完成！")
        
    except Exception as e:
        print(f"数据库更新失败: {e}")