"""
维修记录模型
"""
from datetime import datetime, date
from .base import db, BaseModel


class Maintenance(BaseModel):
    """维修报告模型"""
    __tablename__ = 'maintenance'

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False, index=True)
    problem_description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, urgent
    status = db.Column(db.String(20), default='reported', index=True)  # reported, assigned, in_progress, completed, cancelled
    reported_by = db.Column(db.String(100), nullable=False)
    reporter_contact = db.Column(db.String(50), nullable=True)
    assigned_to = db.Column(db.String(100), nullable=True)
    assigned_at = db.Column(db.DateTime, nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    completion_date = db.Column(db.Date, nullable=True)
    cost = db.Column(db.Numeric(10, 2), nullable=True)
    materials_used = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    satisfaction_rating = db.Column(db.Integer, nullable=True)  # 1-5评分

    def to_dict(self, include_details=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'room_id': self.room_id,
            'problem_description': self.problem_description,
            'priority': self.priority,
            'priority_text': self.get_priority_text(),
            'status': self.status,
            'status_text': self.get_status_text(),
            'reported_by': self.reported_by,
            'reporter_contact': self.reporter_contact,
            'assigned_to': self.assigned_to,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'completion_date': self.completion_date.isoformat() if self.completion_date else None,
            'cost': float(self.cost) if self.cost else None,
            'materials_used': self.materials_used,
            'notes': self.notes,
            'satisfaction_rating': self.satisfaction_rating,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_details:
            data['room'] = self.room.to_dict() if self.room else None

        return data

    def get_priority_text(self):
        """获取优先级文本"""
        priority_map = {
            'low': '低',
            'medium': '中',
            'high': '高',
            'urgent': '紧急'
        }
        return priority_map.get(self.priority, '未知')

    def get_status_text(self):
        """获取状态文本"""
        status_map = {
            'reported': '已报修',
            'assigned': '已分配',
            'in_progress': '维修中',
            'completed': '已完成',
            'cancelled': '已取消'
        }
        return status_map.get(self.status, '未知')

    def assign(self, assigned_to):
        """分配维修人员"""
        self.assigned_to = assigned_to
        self.assigned_at = datetime.utcnow()
        self.status = 'assigned'
        self.save()

    def start(self):
        """开始维修"""
        self.status = 'in_progress'
        self.start_date = date.today()
        self.save()

    def complete(self, cost=None, materials=None, notes=None):
        """完成维修"""
        self.status = 'completed'
        self.completion_date = date.today()
        if cost is not None:
            self.cost = cost
        if materials:
            self.materials_used = materials
        if notes:
            self.notes = notes
        self.save()

    def __repr__(self):
        return f'<Maintenance {self.id} - {self.status}>'
