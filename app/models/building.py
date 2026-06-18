from .base import db, BaseModel


class Building(BaseModel):
    """宿舍楼模型"""
    __tablename__ = 'building'

    id = db.Column(db.Integer, primary_key=True)
    building_name = db.Column(db.String(100), nullable=False, index=True)
    building_number = db.Column(db.Integer, unique=True, nullable=False)
    address = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    floors = db.Column(db.Integer, nullable=False, default=1)
    description = db.Column(db.Text, nullable=True)

    # 关联
    rooms = db.relationship('Room', backref='building', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_rooms=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'building_name': self.building_name,
            'building_number': self.building_number,
            'address': self.address,
            'phone': self.phone,
            'floors': self.floors,
            'description': self.description,
            'room_count': len(self.rooms),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_rooms:
            data['rooms'] = [room.to_dict() for room in self.rooms]

        return data

    @property
    def total_occupancy(self):
        """计算总入住人数"""
        return sum(room.current_occupancy for room in self.rooms)

    @property
    def total_capacity(self):
        """计算总容量"""
        return sum(room.capacity for room in self.rooms)

    @property
    def occupancy_rate(self):
        """计算入住率"""
        if self.total_capacity == 0:
            return 0
        return round((self.total_occupancy / self.total_capacity) * 100, 2)

    def __repr__(self):
        return f'<Building {self.building_name}>'
