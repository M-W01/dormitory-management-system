"""
认证路由模块
"""
from functools import wraps
from flask import Blueprint, request, jsonify, session, render_template
from datetime import datetime

from app.models import Admin, LoginLog

bp = Blueprint('auth', __name__)


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            if request.is_json:
                return jsonify({'error': '请先登录', 'code': 401}), 401
            return render_template('login.html'), 401
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """管理员权限验证装饰器"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        admin_id = session.get('admin_id')
        admin = Admin.query.get(admin_id)
        if not admin or not admin.is_active:
            session.clear()
            if request.is_json:
                return jsonify({'error': '账户已被禁用', 'code': 403}), 403
            return render_template('login.html', error='账户已被禁用'), 403
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """管理员登录"""
    if request.method == 'GET':
        if 'admin_id' in session:
            return render_template('dashboard.html')
        return render_template('login.html')

    # POST请求处理
    if request.is_json:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
    else:
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

    # 验证输入
    if not username or not password:
        error_msg = '用户名和密码不能为空'
        if request.is_json:
            return jsonify({'error': error_msg, 'code': 400}), 400
        return render_template('login.html', error=error_msg), 400

    # 查找管理员
    admin = Admin.query.filter_by(username=username).first()

    if not admin:
        # 记录失败日志
        LoginLog.log_login_attempt(username, 'failed', '用户不存在')
        error_msg = '用户名或密码错误'
        if request.is_json:
            return jsonify({'error': error_msg, 'code': 401}), 401
        return render_template('login.html', error=error_msg), 401

    # 检查账户是否被锁定
    if admin.is_locked():
        remaining = int((admin.locked_until - datetime.utcnow()).total_seconds() / 60)
        LoginLog.log_login_attempt(username, 'locked', f'账户锁定中，剩余{remaining}分钟', admin.id)
        error_msg = f'账户已锁定，请{remaining}分钟后重试'
        if request.is_json:
            return jsonify({'error': error_msg, 'code': 403}), 403
        return render_template('login.html', error=error_msg), 403

    # 验证密码
    if not admin.check_password(password):
        # 增加失败次数
        admin.increment_login_attempts()
        LoginLog.log_login_attempt(username, 'failed', '密码错误', admin.id)
        error_msg = '用户名或密码错误'
        if request.is_json:
            return jsonify({'error': error_msg, 'code': 401}), 401
        return render_template('login.html', error=error_msg), 401

    # 登录成功
    admin.update_login_info()
    session['admin_id'] = admin.id
    session['admin_username'] = admin.username
    session['admin_role'] = admin.role
    session.permanent = True

    # 记录成功日志
    LoginLog.log_login_attempt(username, 'success', None, admin.id)

    if request.is_json:
        return jsonify({
            'message': '登录成功',
            'admin': admin.to_dict(),
            'code': 200
        })

    return render_template('dashboard.html')


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """管理员登出"""
    admin_id = session.get('admin_id')
    if admin_id:
        admin = Admin.query.get(admin_id)
        if admin:
            LoginLog.log_login_attempt(admin.username, 'logout', None, admin.id)

    session.clear()

    if request.is_json:
        return jsonify({'message': '登出成功', 'code': 200})

    return render_template('login.html')


@bp.route('/check', methods=['GET'])
def check_auth():
    """检查登录状态"""
    if 'admin_id' in session:
        admin = Admin.query.get(session['admin_id'])
        if admin and admin.is_active:
            return jsonify({
                'authenticated': True,
                'admin': admin.to_dict(),
                'code': 200
            })

    return jsonify({
        'authenticated': False,
        'code': 401
    }), 401


@bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """修改密码"""
    data = request.get_json()
    if not data:
        return jsonify({'error': '无效的请求数据', 'code': 400}), 400

    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')
    confirm_password = data.get('confirm_password', '')

    # 验证输入
    if not all([old_password, new_password, confirm_password]):
        return jsonify({'error': '所有字段都是必填的', 'code': 400}), 400

    if new_password != confirm_password:
        return jsonify({'error': '两次输入的新密码不一致', 'code': 400}), 400

    if len(new_password) < 6:
        return jsonify({'error': '新密码长度至少6位', 'code': 400}), 400

    # 获取当前管理员
    admin_id = session.get('admin_id')
    admin = Admin.query.get(admin_id)

    if not admin:
        return jsonify({'error': '管理员不存在', 'code': 404}), 404

    # 验证旧密码
    if not admin.check_password(old_password):
        return jsonify({'error': '原密码不正确', 'code': 401}), 401

    # 设置新密码
    try:
        admin.set_password(new_password)
        admin.save()
        return jsonify({'message': '密码修改成功', 'code': 200})
    except ValueError as e:
        return jsonify({'error': str(e), 'code': 400}), 400
