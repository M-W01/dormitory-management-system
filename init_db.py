#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
宿舍管理系统 - 数据库初始化脚本
"""

import os
import sys
import pymysql
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def create_database():
    """创建数据库"""
    try:
        # 连接MySQL服务器（不指定数据库）
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            # 创建数据库
            db_name = os.getenv('DB_NAME', 'dormitory_management')
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"✓ 数据库 '{db_name}' 创建成功")
            
        connection.close()
        
    except Exception as e:
        print(f"✗ 创建数据库失败: {e}")
        return False
    
    return True

def execute_sql_file():
    """执行SQL文件"""
    try:
        # 连接指定数据库
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'dormitory_management'),
            charset='utf8mb4',
            autocommit=True
        )
        
        # 读取SQL文件
        sql_file = 'database.sql'
        if not os.path.exists(sql_file):
            print(f"✗ SQL文件不存在: {sql_file}")
            return False
            
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 执行SQL语句
        with connection.cursor() as cursor:
            # 分割SQL语句并执行
            sql_statements = sql_content.split(';')
            for statement in sql_statements:
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    try:
                        cursor.execute(statement)
                        print(f"✓ 执行SQL: {statement[:50]}...")
                    except Exception as e:
                        print(f"✗ SQL执行失败: {statement[:50]}... - {e}")
        
        connection.close()
        print("✓ 数据库表结构初始化完成")
        
    except Exception as e:
        print(f"✗ 执行SQL文件失败: {e}")
        return False
    
    return True

def verify_setup():
    """验证设置"""
    try:
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'dormitory_management'),
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            # 检查表是否存在
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"✓ 发现 {len(tables)} 个数据表:")
            for table in tables:
                print(f"  - {table[0]}")
                
            # 检查管理员账户
            cursor.execute("SELECT username, email FROM admin WHERE username = 'admin'")
            admin = cursor.fetchone()
            if admin:
                print(f"✓ 默认管理员账户存在: {admin[0]} ({admin[1]})")
            else:
                print("✗ 默认管理员账户不存在")
        
        connection.close()
        
    except Exception as e:
        print(f"✗ 验证失败: {e}")
        return False
    
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("宿舍管理系统 - 数据库初始化")
    print("=" * 50)
    
    # 检查环境变量
    print("检查数据库配置...")
    required_vars = ['DB_HOST', 'DB_PORT', 'DB_USER', 'DB_NAME']
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✓ {var}: {value}")
        else:
            print(f"✗ 缺少环境变量: {var}")
            return
    
    # 执行初始化步骤
    print("\n开始数据库初始化...")
    
    if not create_database():
        print("数据库初始化失败")
        return
    
    if not execute_sql_file():
        print("表结构初始化失败")
        return
    
    if not verify_setup():
        print("验证失败")
        return
    
    print("\n" + "=" * 50)
    print("✓ 数据库初始化完成!")
    print("现在可以运行宿舍管理系统了。")
    print("=" * 50)
    
    # 显示启动说明
    print("\n启动说明:")
    print("1. 确保MySQL服务正在运行")
    print("2. 运行: python app.py")
    print("3. 访问: http://localhost:5000")
    print("4. 默认管理员账户: admin / admin123")

if __name__ == '__main__':
    main()