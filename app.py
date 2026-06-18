"""
宿舍管理系统主应用
"""
from flask import Flask, render_template, redirect, url_for, session, request, jsonify, flash
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 创建Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-secret-key')

# 数据库配置 - 确保instance目录存在
instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
os.makedirs(instance_path, exist_ok=True)

if os.getenv('DB_TYPE', 'mysql') == 'sqlite':
    db_name = os.getenv('DB_NAME', 'dormitory_management.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(instance_path, db_name)}"
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化扩展
CORS(app)

# 导入模型和数据库对象
from models import db, Admin, Building, Room, Student, Accommodation, Visitor, Maintenance, Fee, Announcement

# 导入路由
from routes import api
from admin_routes import admin_bp
app.register_blueprint(api, url_prefix='/api')
app.register_blueprint(admin_bp, url_prefix='/admin')

# 默认路由 - 重定向到登录页面
@app.route('/')
def index():
    return redirect(url_for('admin.login'))

# 初始化数据库
db.init_app(app)

# 创建数据库表
with app.app_context():
    db.create_all()
    
    # 检查是否已存在管理员账户
    if not Admin.query.first():
        # 创建默认管理员账户
        default_admin = Admin(
            username='admin',
            real_name='系统管理员',
            email='admin@dormitory.com'
        )
        default_admin.set_password('admin123')
        db.session.add(default_admin)
        db.session.commit()
        print("默认管理员账户已创建: admin / admin123")

if __name__ == '__main__':
    app.run(
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('DEBUG', 'True').lower() == 'true'
    )