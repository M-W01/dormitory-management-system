from .base import db, BaseModel


class Student(BaseModel):
    """学生模型"""
    __tablename__ = 'student'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # male, female
    college = db.Column(db.String(100), nullable=True)
    major = db.Column(db.String(100), nullable=True)
    grade = db.Column(db.String(20), nullable=True)
    class_name = db.Column(db.String(50), nullable=True)  # 班级
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    emergency_contact = db.Column(db.String(50), nullable=True)
    emergency_phone = db.Column(db.String(20), nullable=True)
    id_card = db.Column(db.String(18), nullable=True)  # 身份证号
    birth_date = db.Column(db.Date, nullable=True)
    address = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(20), default='active', index=True)  # active, graduated, transferred, suspended

    # 关联
    accommodations = db.relationship('Accommodation', backref='student', lazy=True)
    visitors = db.relationship('Visitor', backref='student_visited', lazy=True,
                               foreign_keys='Visitor.student_visited_id')
    fees = db.relationship('Fee', backref='student', lazy=True)

    def to_dict(self, include_accommodations=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.name,
            'gender': self.gender,
            'gender_text': '男' if self.gender == 'male' else '女' if self.gender == 'female' else '其他',
            'college': self.college,
            'major': self.major,
            'grade': self.grade,
            'class_name': self.class_name,
            'phone': self.phone,
            'email': self.email,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'id_card': self.id_card,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'address': self.address,
            'status': self.status,
            'status_text': self.get_status_text(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_accommodations:
            current_acc = self.get_current_accommodation()
            data['current_accommodation'] = current_acc.to_dict() if current_acc else None
            data['accommodation_history'] = [acc.to_dict() for acc in self.accommodations]

        return data

    def get_status_text(self):
        """获取状态文本"""
        status_map = {
            'active': '在校',
            'graduated': '毕业',
            'transferred': '转学',
            'suspended': '休学'
        }
        return status_map.get(self.status, '未知')

    def get_current_accommodation(self):
        """获取当前住宿记录"""
        for acc in self.accommodations:
            if acc.status == 'current':
                return acc
        return None

    def is_accommodated(self):
        """检查是否已入住"""
        return self.get_current_accommodation() is not None

    def __repr__(self):
        return f'<Student {self.student_id} {self.name}>'
