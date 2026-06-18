"""
管理员和审计日志模型
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask import request, session
from .base import db, BaseModel, AuditMixin


class Admin(BaseModel, AuditMixin):
    """管理员模型"""
    __tablename__ = 'admin'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    avatar = db.Column(db.String(255), nullable=True)
    last_login = db.Column(db.DateTime, nullable=True)
    last_login_ip = db.Column(db.String(50), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    role = db.Column(db.String(20), default='admin', nullable=False)

    # 登录失败次数
    login_attempts = db.Column(db.Integer, default=0, nullable=False)
    locked_until = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        """设置密码（使用更强的哈希）"""
        if not password or len(password) < 6:
            raise ValueError('密码长度必须至少6位')
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def update_login_info(self, ip_address=None):
        """更新登录信息"""
        self.last_login = datetime.utcnow()
        self.last_login_ip = ip_address or request.remote_addr
        self.login_attempts = 0
        self.locked_until = None
        db.session.commit()

    def is_locked(self):
        """检查账户是否被锁定"""
        if self.locked_until and self.locked_until > datetime.utcnow():
            return True
        return False

    def lock_account(self, minutes=30):
        """锁定账户"""
        self.locked_until = datetime.utcnow() + __import__('datetime').timedelta(minutes=minutes)
        db.session.commit()

    def increment_login_attempts(self):
        """增加登录失败次数"""
        self.login_attempts += 1
        if self.login_attempts >= 5:
            self.lock_account(30)
        db.session.commit()

    def to_dict(self):
        """转换为字典（不包含敏感信息）"""
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'email': self.email,
            'phone': self.phone,
            'avatar': self.avatar,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'is_active': self.is_active,
            'role': self.role,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<Admin {self.username}>'


class LoginLog(BaseModel):
    """登录日志模型"""
    __tablename__ = 'login_log'

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('admin.id'), nullable=True)
    username = db.Column(db.String(50), nullable=False)
    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)
    login_status = db.Column(db.String(20), nullable=False)  # success, failed, locked
    failure_reason = db.Column(db.String(200), nullable=True)

    # 关联
    admin = db.relationship('Admin', backref='login_logs', lazy=True)

    @staticmethod
    def log_login_attempt(username, status, reason=None, admin_id=None):
        """记录登录尝试"""
        log = LoginLog(
            admin_id=admin_id,
            username=username,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string[:500] if request.user_agent else None,
            login_status=status,
            failure_reason=reason
        )
        log.save()
        return log


class OperationLog(BaseModel):
    """操作日志模型"""
    __tablename__ = 'operation_log'

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('admin.id'), nullable=True)
    operation_type = db.Column(db.String(50), nullable=False)  # CREATE, UPDATE, DELETE, EXPORT, etc.
    module = db.Column(db.String(50), nullable=False)  # student, room, building, etc.
    description = db.Column(db.String(500), nullable=False)
    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)
    request_method = db.Column(db.String(10), nullable=True)
    request_url = db.Column(db.String(500), nullable=True)
    request_data = db.Column(db.Text, nullable=True)
    response_status = db.Column(db.Integer, nullable=True)

    # 关联
    admin = db.relationship('Admin', backref='operation_logs', lazy=True)

    @staticmethod
    def log_operation(operation_type, module, description, request_data=None, response_status=None):
        """记录操作"""
        admin_id = session.get('admin_id')

        log = OperationLog(
            admin_id=admin_id,
            operation_type=operation_type,
            module=module,
            description=description,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string[:500] if request.user_agent else None,
            request_method=request.method,
            request_url=request.url,
            request_data=str(request_data)[:2000] if request_data else None,
            response_status=response_status
        )
        log.save()
        return log

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'admin_id': self.admin_id,
            'admin_username': self.admin.username if self.admin else None,
            'operation_type': self.operation_type,
            'module': self.module,
            'description': self.description,
            'ip_address': self.ip_address,
            'request_method': self.request_method,
            'request_url': self.request_url,
            'created_at': self.created_at.isoformat()
        }
