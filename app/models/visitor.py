"""
访客记录模型
"""
from datetime import datetime, date, time
from .base import db, BaseModel


class Visitor(BaseModel):
    """访客登记模型"""
    __tablename__ = 'visitor'

    id = db.Column(db.Integer, primary_key=True)
    visitor_name = db.Column(db.String(50), nullable=False)
    visitor_phone = db.Column(db.String(20), nullable=True)
    visit_purpose = db.Column(db.String(100), nullable=True)
    visit_date = db.Column(db.Date, nullable=False, index=True)
    visit_time = db.Column(db.Time, nullable=False)
    leave_time = db.Column(db.Time, nullable=True)
    student_visited_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False, index=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    id_card = db.Column(db.String(50), nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='checked_in')  # checked_in, checked_out

    def to_dict(self, include_details=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'visitor_name': self.visitor_name,
            'visitor_phone': self.visitor_phone,
            'visit_purpose': self.visit_purpose,
            'visit_date': self.visit_date.isoformat(),
            'visit_time': self.visit_time.isoformat() if self.visit_time else None,
            'leave_time': self.leave_time.isoformat() if self.leave_time else None,
            'id_card': self.id_card,
            'remarks': self.remarks,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

        if include_details:
            data['student_visited'] = self.student_visited.to_dict() if self.student_visited else None
            data['room'] = self.room.to_dict() if self.room else None
            data['duration'] = self.duration_minutes

        return data

    @property
    def duration_minutes(self):
        """计算访问时长（分钟）"""
        if not self.leave_time:
            return None

        visit_datetime = datetime.combine(self.visit_date, self.visit_time)
        leave_datetime = datetime.combine(self.visit_date, self.leave_time)

        # 如果离开时间早于访问时间，说明跨天了
        if leave_datetime < visit_datetime:
            leave_datetime += __import__('datetime').timedelta(days=1)

        return int((leave_datetime - visit_datetime).total_seconds() / 60)

    def checkout(self, leave_time=None):
        """访客签离"""
        self.status = 'checked_out'
        self.leave_time = leave_time or datetime.now().time()
        self.save()

    @staticmethod
    def get_statistics():
        """获取访客统计"""
        from sqlalchemy import func

        today = date.today()
        month_start = today.replace(day=1)

        stats = {
            'today_visitors': Visitor.query.filter(
                Visitor.visit_date == today
            ).count(),
            'current_visitors': Visitor.query.filter(
                Visitor.status == 'checked_in'
            ).count(),
            'month_visitors': Visitor.query.filter(
                Visitor.visit_date >= month_start
            ).count(),
            'total_visitors': Visitor.query.count()
        }

        return stats

    def __repr__(self):
        return f'<Visitor {self.visitor_name}>'
