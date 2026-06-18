"""
宿舍管理系统数据模型
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# 数据库对象将在app.py中初始化
db = SQLAlchemy()

# 管理员模型
class Admin(db.Model):
    __tablename__ = 'admin'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }

# 宿舍楼模型
class Building(db.Model):
    __tablename__ = 'building'
    
    id = db.Column(db.Integer, primary_key=True)
    building_name = db.Column(db.String(100), nullable=False)
    building_number = db.Column(db.Integer, unique=True, nullable=False)
    address = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    floors = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    rooms = db.relationship('Room', backref='building', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'building_name': self.building_name,
            'building_number': self.building_number,
            'address': self.address,
            'phone': self.phone,
            'floors': self.floors,
            'description': self.description,
            'room_count': len(self.rooms),
            'created_at': self.created_at.isoformat(),
            'rooms': [room.to_dict() for room in self.rooms]
        }

# 宿舍房间模型
class Room(db.Model):
    __tablename__ = 'room'
    
    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey('building.id'), nullable=False)
    room_number = db.Column(db.String(20), nullable=False)
    floor_number = db.Column(db.Integer, nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=4)
    current_occupancy = db.Column(db.Integer, nullable=False, default=0)
    room_type = db.Column(db.String(20), default='standard')
    status = db.Column(db.String(20), default='available')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    accommodations = db.relationship('Accommodation', backref='room', lazy=True)
    visitors = db.relationship('Visitor', backref='room', lazy=True)
    maintenance_reports = db.relationship('Maintenance', backref='room', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'building_id': self.building_id,
            'building_name': self.building.building_name,
            'room_number': self.room_number,
            'floor_number': self.floor_number,
            'capacity': self.capacity,
            'current_occupancy': self.current_occupancy,
            'room_type': self.room_type,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

# 学生模型
class Student(db.Model):
    __tablename__ = 'student'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    college = db.Column(db.String(100))
    major = db.Column(db.String(100))
    grade = db.Column(db.String(20))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    emergency_contact = db.Column(db.String(50))
    emergency_phone = db.Column(db.String(20))
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    accommodations = db.relationship('Accommodation', backref='student', lazy=True)
    visitors = db.relationship('Visitor', backref='student_visited', lazy=True, foreign_keys='Visitor.student_visited_id')
    fees = db.relationship('Fee', backref='student', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.name,
            'gender': self.gender,
            'college': self.college,
            'major': self.major,
            'grade': self.grade,
            'phone': self.phone,
            'email': self.email,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

# 住宿记录模型
class Accommodation(db.Model):
    __tablename__ = 'accommodation'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='current')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.name,
            'room_id': self.room_id,
            'room_info': self.room.to_dict(),
            'check_in_date': self.check_in_date.isoformat(),
            'check_out_date': self.check_out_date.isoformat() if self.check_out_date else None,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

# 访客登记模型
class Visitor(db.Model):
    __tablename__ = 'visitor'
    
    id = db.Column(db.Integer, primary_key=True)
    visitor_name = db.Column(db.String(50), nullable=False)
    visitor_phone = db.Column(db.String(20))
    visit_purpose = db.Column(db.String(100))
    visit_date = db.Column(db.Date, nullable=False)
    visit_time = db.Column(db.Time, nullable=False)
    leave_time = db.Column(db.Time)
    student_visited_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    id_card = db.Column(db.String(50))
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'visitor_name': self.visitor_name,
            'visitor_phone': self.visitor_phone,
            'visit_purpose': self.visit_purpose,
            'visit_date': self.visit_date.isoformat(),
            'visit_time': self.visit_time.isoformat() if self.visit_time else None,
            'leave_time': self.leave_time.isoformat() if self.leave_time else None,
            'student_visited': self.student_visited.to_dict(),
            'room': self.room.to_dict(),
            'id_card': self.id_card,
            'remarks': self.remarks,
            'created_at': self.created_at.isoformat()
        }

# 维修报告模型
class Maintenance(db.Model):
    __tablename__ = 'maintenance'
    
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    problem_description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), default='medium')
    status = db.Column(db.String(20), default='reported')
    reported_by = db.Column(db.String(100), nullable=False)
    assigned_to = db.Column(db.String(100))
    completion_date = db.Column(db.Date)
    cost = db.Column(db.Numeric(10, 2))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'room': self.room.to_dict(),
            'problem_description': self.problem_description,
            'priority': self.priority,
            'status': self.status,
            'reported_by': self.reported_by,
            'assigned_to': self.assigned_to,
            'completion_date': self.completion_date.isoformat() if self.completion_date else None,
            'cost': float(self.cost) if self.cost else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

# 费用管理模型
class Fee(db.Model):
    __tablename__ = 'fee'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    fee_type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    paid_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='pending')
    payment_method = db.Column(db.String(20))
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student': self.student.to_dict(),
            'fee_type': self.fee_type,
            'amount': float(self.amount),
            'due_date': self.due_date.isoformat(),
            'paid_date': self.paid_date.isoformat() if self.paid_date else None,
            'status': self.status,
            'payment_method': self.payment_method,
            'remarks': self.remarks,
            'created_at': self.created_at.isoformat()
        }

# 通知公告模型
class Announcement(db.Model):
    __tablename__ = 'announcement'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), default='general')
    priority = db.Column(db.String(20), default='medium')
    target_audience = db.Column(db.String(20), default='all')
    created_by = db.Column(db.String(100), nullable=False)
    published_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='draft')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'type': self.type,
            'priority': self.priority,
            'target_audience': self.target_audience,
            'created_by': self.created_by,
            'published_at': self.published_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'status': self.status
        }