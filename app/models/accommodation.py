"""
住宿记录模型
"""
from datetime import datetime, date
from .base import db, BaseModel


class Accommodation(BaseModel):
    """住宿记录模型"""
    __tablename__ = 'accommodation'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False, index=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False, index=True)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='current', index=True)  # current, history
    notes = db.Column(db.Text, nullable=True)

    def to_dict(self, include_details=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'student_id': self.student_id,
            'room_id': self.room_id,
            'check_in_date': self.check_in_date.isoformat(),
            'check_out_date': self.check_out_date.isoformat() if self.check_out_date else None,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_details:
            data['student_name'] = self.student.name if self.student else None
            data['student_id_card'] = self.student.student_id if self.student else None
            data['room_info'] = self.room.to_dict() if self.room else None
            data['duration_days'] = self.duration_days

        return data

    @property
    def duration_days(self):
        """计算住宿天数"""
        end_date = self.check_out_date or date.today()
        return (end_date - self.check_in_date).days

    def checkout(self, checkout_date=None):
        """办理退房"""
        self.status = 'history'
        self.check_out_date = checkout_date or date.today()

        # 更新房间入住人数
        if self.room:
            self.room.update_occupancy(-1)

        self.save()

    def __repr__(self):
        return f'<Accommodation {self.student.name if self.student else "Unknown"} - {self.room.room_number if self.room else "Unknown"}>'
