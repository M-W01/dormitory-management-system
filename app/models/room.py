from .base import db, BaseModel


class Room(BaseModel):
    """宿舍房间模型"""
    __tablename__ = 'room'

    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey('building.id'), nullable=False, index=True)
    room_number = db.Column(db.String(20), nullable=False)
    floor_number = db.Column(db.Integer, nullable=False, default=1)
    capacity = db.Column(db.Integer, nullable=False, default=4)
    current_occupancy = db.Column(db.Integer, nullable=False, default=0)
    room_type = db.Column(db.String(20), default='standard')  # standard, deluxe, suite
    status = db.Column(db.String(20), default='available')  # available, full, maintenance, reserved
    price = db.Column(db.Numeric(10, 2), nullable=True)
    description = db.Column(db.Text, nullable=True)
    amenities = db.Column(db.String(500), nullable=True)  # 设施清单，JSON格式

    # 关联
    accommodations = db.relationship('Accommodation', backref='room', lazy=True)
    visitors = db.relationship('Visitor', backref='room', lazy=True)
    maintenance_reports = db.relationship('Maintenance', backref='room', lazy=True)

    __table_args__ = (
        db.UniqueConstraint('building_id', 'room_number', name='uix_room_building_number'),
    )

    def to_dict(self, include_accommodations=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'building_id': self.building_id,
            'building_name': self.building.building_name if self.building else None,
            'room_number': self.room_number,
            'floor_number': self.floor_number,
            'capacity': self.capacity,
            'current_occupancy': self.current_occupancy,
            'room_type': self.room_type,
            'status': self.status,
            'price': float(self.price) if self.price else None,
            'description': self.description,
            'amenities': self.amenities,
            'occupancy_rate': self.occupancy_rate,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_accommodations:
            data['accommodations'] = [
                acc.to_dict() for acc in self.accommodations
                if acc.status == 'current'
            ]

        return data

    @property
    def occupancy_rate(self):
        """计算入住率"""
        if self.capacity == 0:
            return 0
        return round((self.current_occupancy / self.capacity) * 100, 2)

    @property
    def is_full(self):
        """检查是否已满"""
        return self.current_occupancy >= self.capacity

    @property
    def available_beds(self):
        """计算剩余床位"""
        return max(0, self.capacity - self.current_occupancy)

    def can_checkin(self):
        """检查是否可以入住"""
        return self.status == 'available' and not self.is_full

    def update_occupancy(self, change=1):
        """更新入住人数"""
        self.current_occupancy += change
        if self.current_occupancy < 0:
            self.current_occupancy = 0
        if self.current_occupancy >= self.capacity:
            self.status = 'full'
        elif self.status == 'full':
            self.status = 'available'

    def __repr__(self):
        return f'<Room {self.building.building_name if self.building else ""}-{self.room_number}>'
