"""
基础模型类
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.orm import declared_attr

db = SQLAlchemy()


class TimestampMixin:
    """时间戳混入类"""
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class AuditMixin:
    """审计混入类"""
    created_by = db.Column(db.String(100), nullable=True)
    updated_by = db.Column(db.String(100), nullable=True)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    deleted_at = db.Column(db.DateTime, nullable=True)
    deleted_by = db.Column(db.String(100), nullable=True)

    def soft_delete(self, user=None):
        """软删除"""
        self.is_deleted = True
        self.deleted_at = datetime.utcnow()
        if user:
            self.deleted_by = user

    def restore(self):
        """恢复软删除"""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None


class BaseModel(db.Model, TimestampMixin):
    """基础模型类"""
    __abstract__ = True

    @declared_attr.directive
    def __tablename__(cls):
        """自动生成表名"""
        return cls.__name__.lower()

    def to_dict(self):
        """转换为字典"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                result[column.name] = value.isoformat()
            else:
                result[column.name] = value
        return result

    def save(self):
        """保存到数据库"""
        db.session.add(self)
        db.session.commit()
        return self

    def delete(self, soft=False, user=None):
        """删除记录"""
        if soft and hasattr(self, 'is_deleted'):
            self.soft_delete(user)
            db.session.commit()
        else:
            db.session.delete(self)
            db.session.commit()


# 自动更新updated_at的事件监听
@event.listens_for(db.Model, 'before_update', propagate=True)
def update_timestamp(mapper, connection, target):
    """更新时自动设置updated_at"""
    if hasattr(target, 'updated_at'):
        target.updated_at = datetime.utcnow()
