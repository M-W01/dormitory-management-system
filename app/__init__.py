"""
宿舍管理系统应用工厂 (可选高级模式)
主应用入口为 app.py，此包为未来扩展预留。
"""
import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

try:
    from flask_cors import CORS
    from flask_sqlalchemy import SQLAlchemy
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False

try:
    from flask_migrate import Migrate
    HAS_MIGRATE = True
except ImportError:
    HAS_MIGRATE = False

db = SQLAlchemy() if HAS_DEPS else None
migrate = Migrate() if HAS_MIGRATE else None


def create_app(config_name=None):
    """应用工厂函数"""
    if not HAS_DEPS:
        raise ImportError('请安装依赖: pip install flask flask-cors flask-sqlalchemy')

    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__,
                template_folder='../templates',
                static_folder='../static')

    from config import config
    app.config.from_object(config[config_name])

    if db:
        db.init_app(app)
    if migrate:
        migrate.init_app(app, db)
    if HAS_DEPS:
        CORS(app, supports_credentials=True)

    # 注册蓝图
    try:
        from app.routes import auth, admin, api, export, backup
        app.register_blueprint(auth.bp, url_prefix='/auth')
        app.register_blueprint(admin.bp, url_prefix='/admin')
        app.register_blueprint(api.bp, url_prefix='/api')
        app.register_blueprint(export.bp, url_prefix='/api/export')
        app.register_blueprint(backup.bp, url_prefix='/api/backup')
    except ImportError:
        pass

    # 注册错误处理器
    try:
        from app.utils.error_handlers import register_error_handlers
        register_error_handlers(app)
    except ImportError:
        pass

    # 注册模板过滤器
    try:
        from app.utils.filters import register_filters
        register_filters(app)
    except ImportError:
        pass

    setup_logging(app)
    create_directories(app)

    with app.app_context():
        if db:
            db.create_all()
        init_default_data()

    return app


def setup_logging(app):
    """配置日志"""
    if not os.path.exists('logs'):
        os.makedirs('logs', exist_ok=True)

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    try:
        file_handler = RotatingFileHandler(
            app.config.get('LOG_FILE', 'logs/app.log'),
            maxBytes=10485760,
            backupCount=10,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))
        app.logger.addHandler(file_handler)
    except Exception:
        pass

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.DEBUG if app.config.get('DEBUG') else logging.INFO)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))

    app.logger.info('宿舍管理系统启动')


def create_directories(app):
    """创建必要的目录"""
    directories = [
        app.config.get('UPLOAD_FOLDER'),
        app.config.get('BACKUP_FOLDER'),
        app.config.get('EXPORT_FOLDER'),
        'logs'
    ]
    for directory in directories:
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)


def init_default_data():
    """初始化默认数据"""
    try:
        from app.models import Admin
        if not Admin.query.first():
            default_admin = Admin(
                username='admin',
                real_name='系统管理员',
                email='admin@dormitory.com'
            )
            default_admin.set_password('admin123')
            db.session.add(default_admin)
            db.session.commit()
            print("默认管理员账户已创建: admin / admin123")
    except ImportError:
        pass
