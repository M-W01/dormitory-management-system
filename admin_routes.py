"""
宿舍管理系统管理界面路由
"""
from flask import render_template, request, jsonify, session, redirect, url_for, Blueprint
from models import *

# 创建管理界面蓝图
admin_bp = Blueprint('admin', __name__)

# 管理员登录页面
@admin_bp.route('/login')
def login():
    if 'admin_id' in session:
        return redirect(url_for('admin.dashboard'))
    return render_template('login.html')

# 管理员首页
@admin_bp.route('/')
@admin_bp.route('/dashboard')
def dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    
    # 获取统计数据
    stats = {
        'students_total': Student.query.count(),
        'students_active': Student.query.filter_by(status='active').count(),
        'rooms_total': Room.query.count(),
        'rooms_available': Room.query.filter_by(status='available').count(),
        'accommodations_current': Accommodation.query.filter_by(status='current').count(),
        'maintenance_pending': Maintenance.query.filter_by(status='reported').count(),
        'fees_pending': Fee.query.filter_by(status='pending').count()
    }
    
    return render_template('dashboard.html', stats=stats)

# 学生管理页面
@admin_bp.route('/students')
def students():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    return render_template('students.html')

# 宿舍管理页面 - 楼栋管理
@admin_bp.route('/buildings')
def buildings():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    
    buildings = Building.query.all()
    return render_template('buildings.html', buildings=buildings)

# 房间管理页面
@admin_bp.route('/rooms')
def rooms():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    
    rooms = Room.query.all()
    buildings = Building.query.all()
    return render_template('rooms.html', rooms=rooms, buildings=buildings)

# 住宿管理页面
@admin_bp.route('/accommodation')
def accommodation():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    
    students = Student.query.filter_by(status='active').all()
    rooms = Room.query.filter_by(status='available').all()
    return render_template('accommodation.html', students=students, rooms=rooms)

# 访客登记页面
@admin_bp.route('/visitors')
def visitors():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    return render_template('visitors.html')

# 维修管理页面
@admin_bp.route('/maintenance')
def maintenance():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    
    rooms = Room.query.all()
    return render_template('maintenance.html', rooms=rooms)

# 费用管理页面
@admin_bp.route('/fees')
def fees():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    
    students = Student.query.filter_by(status='active').all()
    return render_template('fees.html', students=students)

# 公告管理页面
@admin_bp.route('/announcements')
def announcements():
    if 'admin_id' not in session:
        return redirect(url_for('admin.login'))
    return render_template('announcements.html')