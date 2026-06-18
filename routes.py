"""
宿舍管理系统API路由
"""
from flask import Blueprint, request, jsonify, session
from datetime import datetime, date
from models import *
from werkzeug.security import check_password_hash
import traceback

# 创建蓝图
api = Blueprint('api', __name__)

# 管理员登录
@api.route('/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': '用户名和密码不能为空'}), 400
        
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            session['admin_id'] = admin.id
            session['admin_username'] = admin.username
            return jsonify({
                'message': '登录成功',
                'admin': admin.to_dict()
            })
        else:
            return jsonify({'error': '用户名或密码错误'}), 401
            
    except Exception as e:
        return jsonify({'error': f'登录失败: {str(e)}'}), 500

# 管理员登出
@api.route('/admin/logout', methods=['POST'])
def admin_logout():
    session.clear()
    return jsonify({'message': '登出成功'})

# 检查登录状态
@api.route('/admin/check', methods=['GET'])
def check_admin():
    if 'admin_id' in session:
        admin = Admin.query.get(session['admin_id'])
        if admin:
            return jsonify({'authenticated': True, 'admin': admin.to_dict()})
    return jsonify({'authenticated': False}), 401

# ==================== 学生管理API ====================

# 获取所有学生
@api.route('/students', methods=['GET'])
def get_students():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')
        
        query = Student.query
        
        if search:
            query = query.filter(
                Student.name.contains(search) |
                Student.student_id.contains(search) |
                Student.college.contains(search)
            )
        
        students = query.order_by(Student.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'students': [student.to_dict() for student in students.items],
            'total': students.total,
            'pages': students.pages,
            'current_page': page
        })
        
    except Exception as e:
        return jsonify({'error': f'获取学生列表失败: {str(e)}'}), 500

# 获取单个学生信息
@api.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    try:
        student = Student.query.get_or_404(student_id)
        return jsonify(student.to_dict())
    except:
        return jsonify({'error': '学生不存在'}), 404

# 添加学生
@api.route('/students', methods=['POST'])
def add_student():
    try:
        data = request.get_json()
        
        # 检查学号是否已存在
        if Student.query.filter_by(student_id=data.get('student_id')).first():
            return jsonify({'error': '学号已存在'}), 400
        
        student = Student(
            student_id=data.get('student_id'),
            name=data.get('name'),
            gender=data.get('gender'),
            college=data.get('college'),
            major=data.get('major'),
            grade=data.get('grade'),
            phone=data.get('phone'),
            email=data.get('email'),
            emergency_contact=data.get('emergency_contact'),
            emergency_phone=data.get('emergency_phone')
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify({
            'message': '学生添加成功',
            'student': student.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'添加学生失败: {str(e)}'}), 500

# 更新学生信息
@api.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    try:
        student = Student.query.get_or_404(student_id)
        data = request.get_json()
        
        # 检查学号冲突（排除当前学生）
        new_student_id = data.get('student_id')
        if new_student_id != student.student_id:
            if Student.query.filter_by(student_id=new_student_id).first():
                return jsonify({'error': '学号已存在'}), 400
        
        # 更新字段
        for field in ['student_id', 'name', 'gender', 'college', 'major', 
                     'grade', 'phone', 'email', 'emergency_contact', 'emergency_phone', 'status']:
            if field in data:
                setattr(student, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': '学生信息更新成功',
            'student': student.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新学生信息失败: {str(e)}'}), 500

# 删除学生
@api.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    try:
        student = Student.query.get_or_404(student_id)
        
        # 检查是否有住宿记录
        if Accommodation.query.filter_by(student_id=student_id).first():
            return jsonify({'error': '该学生存在住宿记录，无法删除'}), 400
        
        db.session.delete(student)
        db.session.commit()
        
        return jsonify({'message': '学生删除成功'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除学生失败: {str(e)}'}), 500

# ==================== 宿舍管理API ====================

# 获取所有宿舍楼
@api.route('/buildings', methods=['GET'])
def get_buildings():
    try:
        buildings = Building.query.order_by(Building.building_number).all()
        return jsonify([building.to_dict() for building in buildings])
    except Exception as e:
        return jsonify({'error': f'获取宿舍楼列表失败: {str(e)}'}), 500

# 获取单个宿舍楼
@api.route('/buildings/<int:building_id>', methods=['GET'])
def get_building(building_id):
    try:
        building = Building.query.get_or_404(building_id)
        return jsonify(building.to_dict())
    except Exception as e:
        return jsonify({'error': f'宿舍楼不存在: {str(e)}'}), 404

# 添加宿舍楼
@api.route('/buildings', methods=['POST'])
def add_building():
    try:
        data = request.get_json()
        
        # 检查楼号是否已存在
        if Building.query.filter_by(building_number=data.get('building_number')).first():
            return jsonify({'error': '楼号已存在'}), 400
        
        building = Building(
            building_name=data.get('building_name'),
            building_number=data.get('building_number'),
            address=data.get('address', ''),
            phone=data.get('phone', ''),
            floors=data.get('floors'),
            description=data.get('description')
        )
        
        db.session.add(building)
        db.session.commit()
        
        return jsonify({
            'message': '宿舍楼添加成功',
            'building': building.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'添加宿舍楼失败: {str(e)}'}), 500

# 更新宿舍楼
@api.route('/buildings/<int:building_id>', methods=['PUT'])
def update_building(building_id):
    try:
        # 添加详细日志
        print(f"收到更新请求: building_id={building_id}, 请求数据: {request.data}")
        
        # 检查请求是否包含JSON数据
        if not request.is_json:
            return jsonify({'error': '请求必须包含JSON数据'}), 400
        
        data = request.get_json()
        print(f"解析后的JSON数据: {data}")
        
        building = Building.query.get_or_404(building_id)
        
        # 检查楼号是否与其他记录冲突
        if 'building_number' in data and data['building_number'] is not None:
            # 只有当新楼号与当前楼号不同时才检查冲突
            if data['building_number'] != building.building_number:
                if Building.query.filter_by(building_number=data['building_number']).first():
                    return jsonify({'error': '楼号已存在'}), 400
            # 确保不会将楼号设置为NULL
            if data['building_number'] is not None and data['building_number'] != '':
                building.building_number = data['building_number']
        
        # 更新字段 - 对于必填字段，确保不会设置为None
        if 'building_name' in data and data['building_name'] is not None and data['building_name'].strip() != '':
            building.building_name = data['building_name']
        
        if 'floors' in data and data['floors'] is not None:
            building.floors = data['floors']
        
        # 对于可选字段，可以允许更新为None或空字符串
        if 'address' in data:
            building.address = data['address']
        
        if 'phone' in data:
            building.phone = data['phone']
        
        if 'description' in data:
            building.description = data['description']
        
        # 最后的安全检查，确保必填字段不为None
        if building.building_name is None or building.building_name.strip() == '':
            return jsonify({'error': '宿舍楼名称不能为空'}), 400
        
        if building.building_number is None:
            return jsonify({'error': '楼号不能为空'}), 400
        
        if building.floors is None:
            return jsonify({'error': '楼层数不能为空'}), 400
        
        print(f"准备更新的建筑数据: {building.to_dict()}")
        db.session.commit()
        
        return jsonify({
            'message': '宿舍楼更新成功',
            'building': building.to_dict()
        })
        
    except ValueError as e:
        db.session.rollback()
        print(f"值错误: {str(e)}")
        return jsonify({'error': f'数据格式错误: {str(e)}'}), 400
    except TypeError as e:
        db.session.rollback()
        print(f"类型错误: {str(e)}")
        return jsonify({'error': f'数据类型错误: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        print(f"更新失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'更新宿舍楼失败: {str(e)}'}), 500

# 删除宿舍楼
@api.route('/buildings/<int:building_id>', methods=['DELETE'])
def delete_building(building_id):
    try:
        building = Building.query.get(building_id)
        if not building:
            return jsonify({'error': '未找到该宿舍楼'}), 404
        
        # 检查是否有相关联的房间
        rooms_count = Room.query.filter_by(building_id=building_id).count()
        if rooms_count > 0:
            return jsonify({'error': f'该宿舍楼下还有{rooms_count}个房间，无法删除'}), 400
        
        # 检查是否有相关联的住宿记录
        accommodations_count = Accommodation.query.join(Room).filter(Room.building_id == building_id).count()
        if accommodations_count > 0:
            return jsonify({'error': '该宿舍楼下还有住宿记录，无法删除'}), 400
        
        # 删除宿舍楼
        db.session.delete(building)
        db.session.commit()
        
        # 记录操作日志
        print(f"成功删除宿舍楼: {building.building_name} (ID: {building_id})")
        
        return jsonify({
            'message': '宿舍楼删除成功'
        })
    
    except Exception as e:
        db.session.rollback()
        print(f"删除失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'删除宿舍楼失败: {str(e)}'}), 500

@api.route('/buildings/stats', methods=['GET'])
def get_building_stats():
    try:
        # 获取宿舍楼总数
        total_buildings = Building.query.count()
        
        # 获取房间总数
        total_rooms = Room.query.count()
        
        # 获取入住人数
        total_occupancy = Accommodation.query.filter_by(status='current').count()
        
        # 获取可用房间数（当前状态不是满员的房间）
        available_rooms = Room.query.filter_by(status='available').count()
        
        return jsonify({
            'total_buildings': total_buildings,
            'total_rooms': total_rooms,
            'total_occupancy': total_occupancy,
            'available_rooms': available_rooms
        })
    except Exception as e:
        print(f"获取统计数据时出错: {str(e)}")
        return jsonify({
            'total_buildings': 0,
            'total_rooms': 0,
            'total_occupancy': 0,
            'available_rooms': 0
        }), 500

# 获取所有房间
@api.route('/rooms', methods=['GET'])
def get_rooms():
    try:
        building_id = request.args.get('building_id', type=int)
        status = request.args.get('status')
        
        query = Room.query
        
        if building_id:
            query = query.filter(Room.building_id == building_id)
        
        if status:
            query = query.filter(Room.status == status)
        
        rooms = query.order_by(Room.building_id, Room.room_number).all()
        return jsonify([room.to_dict() for room in rooms])
        
    except Exception as e:
        return jsonify({'error': f'获取房间列表失败: {str(e)}'}), 500

# 获取单个房间详情
@api.route('/rooms/<int:room_id>', methods=['GET'])
def get_room(room_id):
    """获取单个房间的详细信息"""
    try:
        room = Room.query.get_or_404(room_id)
        return jsonify(room.to_dict())
    except Exception as e:
        return jsonify({'error': f'获取房间详情失败: {str(e)}'}), 404

# 获取房间统计信息
@api.route('/rooms/statistics', methods=['GET'])
def get_room_statistics():
    """获取房间统计信息"""
    try:
        # 获取总房间数
        total_rooms = Room.query.count()
        
        # 获取不同状态的房间数
        available_rooms = Room.query.filter_by(status='available').count()
        occupied_rooms = Room.query.filter_by(status='occupied').count()
        maintenance_rooms = Room.query.filter_by(status='maintenance').count()
        
        # 计算总容量和当前住宿人数
        rooms = Room.query.all()
        total_capacity = sum(room.capacity for room in rooms)
        current_occupancy = sum(room.current_occupancy for room in rooms)
        occupancy_rate = (current_occupancy / total_capacity * 100) if total_capacity > 0 else 0
        
        return jsonify({
            'total_rooms': total_rooms,
            'available_rooms': available_rooms,
            'occupied_rooms': occupied_rooms,
            'maintenance_rooms': maintenance_rooms,
            'total_capacity': total_capacity,
            'current_occupancy': current_occupancy,
            'occupancy_rate': round(occupancy_rate, 2)
        })
    except Exception as e:
        return jsonify({'error': f'获取房间统计信息失败: {str(e)}'}), 500

# 添加房间
@api.route('/rooms', methods=['POST'])
def add_room():
    try:
        data = request.get_json()
        
        # 检查房间是否已存在
        existing_room = Room.query.filter_by(
            building_id=data.get('building_id'),
            room_number=data.get('room_number')
        ).first()
        
        if existing_room:
            return jsonify({'error': '房间已存在'}), 400
        
        room = Room(
            building_id=data.get('building_id'),
            room_number=data.get('room_number'),
            floor_number=data.get('floor'),  # 使用floor_number但从前端接收floor字段
            capacity=data.get('capacity', 4),
            current_occupancy=data.get('current_occupancy', 0),
            room_type=data.get('room_type', 'standard'),
            status=data.get('status', 'available')
        )
        
        db.session.add(room)
        db.session.commit()
        
        return jsonify({
            'message': '房间添加成功',
            'room': room.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        # 添加更详细的错误日志
        print(f'添加房间失败: {str(e)}')
        return jsonify({'error': f'添加房间失败: {str(e)}'}), 500

# 更新房间信息
@api.route('/rooms/<int:room_id>', methods=['PUT'])
def update_room(room_id):
    """更新房间信息"""
    try:
        room = Room.query.get_or_404(room_id)
        data = request.get_json()
        
        # 更新房间信息
        room.building_id = data.get('building_id', room.building_id)
        room.room_number = data.get('room_number', room.room_number)
        room.floor_number = data.get('floor', room.floor_number)  # 从前端接收floor字段
        room.capacity = data.get('capacity', room.capacity)
        room.current_occupancy = data.get('current_occupancy', room.current_occupancy)
        room.room_type = data.get('room_type', room.room_type)
        room.status = data.get('status', room.status)
        
        db.session.commit()
        
        return jsonify({
            'message': '房间信息更新成功',
            'room': room.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        print(f'更新房间失败: {str(e)}')
        return jsonify({'error': f'更新房间失败: {str(e)}'}), 500

# 删除房间
@api.route('/rooms/<int:room_id>', methods=['DELETE'])
def delete_room(room_id):
    """删除房间"""
    print(f"开始删除房间操作，房间ID: {room_id}")
    try:
        # 尝试获取房间
        print(f"查询房间信息，房间ID: {room_id}")
        room = Room.query.get_or_404(room_id)
        print(f"成功获取房间信息: {room.room_number}, 所在楼栋: {room.building.building_name if room.building else '未知'}")
        
        # 检查是否有当前有效的住宿记录（只检查状态为'current'的记录）
        current_accommodations = Accommodation.query.filter_by(room_id=room.id, status='current').all()
        print(f"检查房间是否有当前有效的住宿记录，有效记录数量: {len(current_accommodations)}")
        if current_accommodations and len(current_accommodations) > 0:
            error_msg = '该房间下仍有住宿记录，无法删除'
            print(f"删除失败: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # 执行删除
        print(f"执行房间删除操作")
        db.session.delete(room)
        print(f"提交删除事务")
        db.session.commit()
        success_msg = f'房间 {room.room_number} 删除成功'
        print(success_msg)
        
        return jsonify({'message': success_msg})
        
    except Exception as e:
        print(f"删除房间时发生异常: {str(e)}")
        print(f"异常类型: {type(e).__name__}")
        print(f"异常堆栈: {traceback.format_exc()}")
        db.session.rollback()
        print("事务已回滚")
        error_msg = f'删除房间失败: {str(e)}'
        return jsonify({'error': error_msg}), 500

# ==================== 住宿管理API ====================

# 获取住宿记录
@api.route('/accommodations', methods=['GET'])
def get_accommodations():
    try:
        status = request.args.get('status', 'current')
        
        accommodations = Accommodation.query.filter_by(status=status).order_by(
            Accommodation.created_at.desc()
        ).all()
        
        return jsonify([accommodation.to_dict() for accommodation in accommodations])
        
    except Exception as e:
        return jsonify({'error': f'获取住宿记录失败: {str(e)}'}), 500

# 办理入住
@api.route('/accommodations/checkin', methods=['POST'])
def checkin():
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        room_id = data.get('room_id')
        check_in_date = data.get('check_in_date')
        notes = data.get('notes')
        
        # 检查学生是否存在
        student = Student.query.get_or_404(student_id)
        
        # 检查房间是否存在且有床位
        room = Room.query.get_or_404(room_id)
        if room.current_occupancy >= room.capacity:
            return jsonify({'error': '房间已满'}), 400
        
        # 检查学生是否已有当前住宿记录
        if Accommodation.query.filter_by(student_id=student_id, status='current').first():
            return jsonify({'error': '该学生已有住宿记录'}), 400
        
        # 创建住宿记录
        accommodation = Accommodation(
            student_id=student_id,
            room_id=room_id,
            check_in_date=datetime.strptime(check_in_date, '%Y-%m-%d').date(),
            notes=notes
        )
        
        # 更新房间入住人数
        room.current_occupancy += 1
        if room.current_occupancy >= room.capacity:
            room.status = 'full'
        
        db.session.add(accommodation)
        db.session.commit()
        
        return jsonify({
            'message': '入住办理成功',
            'accommodation': accommodation.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'入住办理失败: {str(e)}'}), 500

# 办理退房
@api.route('/accommodations/<int:accommodation_id>/checkout', methods=['POST'])
def checkout(accommodation_id):
    try:
        data = request.get_json()
        check_out_date = data.get('check_out_date')
        
        # 获取住宿记录
        accommodation = Accommodation.query.get_or_404(accommodation_id)
        
        if accommodation.status != 'current':
            return jsonify({'error': '该住宿记录不是当前状态'}), 400
        
        # 更新住宿记录
        accommodation.status = 'history'
        accommodation.check_out_date = datetime.strptime(check_out_date, '%Y-%m-%d').date()
        
        # 更新房间入住人数
        room = accommodation.room
        room.current_occupancy = max(0, room.current_occupancy - 1)
        if room.current_occupancy < room.capacity:
            room.status = 'available'
        
        db.session.commit()
        
        return jsonify({
            'message': '退房办理成功',
            'accommodation': accommodation.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'退房办理失败: {str(e)}'}), 500

# ==================== 访客登记API ====================

# 获取访客记录
@api.route('/visitors', methods=['GET'])
def get_visitors():
    try:
        status = request.args.get('status')
        date_filter = request.args.get('date')
        search = request.args.get('search', '')

        query = Visitor.query

        if status:
            if status == 'checked_in':
                query = query.filter(Visitor.leave_time.is_(None))
            elif status == 'checked_out':
                query = query.filter(Visitor.leave_time.isnot(None))

        if date_filter:
            query = query.filter(Visitor.visit_date == datetime.strptime(date_filter, '%Y-%m-%d').date())

        if search:
            query = query.filter(
                Visitor.visitor_name.contains(search) |
                Visitor.visitor_phone.contains(search)
            )

        visitors = query.order_by(Visitor.created_at.desc()).limit(100).all()
        return jsonify([visitor.to_dict() for visitor in visitors])
    except Exception as e:
        return jsonify({'error': f'获取访客记录失败: {str(e)}'}), 500

# 获取访客统计
@api.route('/visitors/statistics', methods=['GET'])
def get_visitor_statistics():
    try:
        today = date.today()
        month_start = today.replace(day=1)

        total_visitors = Visitor.query.count()
        today_visitors = Visitor.query.filter(Visitor.visit_date == today).count()
        current_visitors = Visitor.query.filter(Visitor.leave_time.is_(None)).count()
        month_visitors = Visitor.query.filter(Visitor.visit_date >= month_start).count()

        return jsonify({
            'total_visitors': total_visitors,
            'today_visitors': today_visitors,
            'current_visitors': current_visitors,
            'month_visitors': month_visitors
        })
    except Exception as e:
        return jsonify({'error': f'获取访客统计失败: {str(e)}'}), 500

# 添加访客登记
@api.route('/visitors', methods=['POST'])
def add_visitor():
    try:
        data = request.get_json()

        visitor = Visitor(
            visitor_name=data.get('visitor_name'),
            visitor_phone=data.get('visitor_phone'),
            visit_purpose=data.get('visit_purpose'),
            visit_date=datetime.strptime(data.get('visit_date'), '%Y-%m-%d').date(),
            visit_time=datetime.strptime(data.get('visit_time'), '%H:%M').time(),
            student_visited_id=data.get('student_visited_id'),
            room_id=data.get('room_id'),
            id_card=data.get('id_card'),
            remarks=data.get('remarks')
        )

        db.session.add(visitor)
        db.session.commit()

        return jsonify({
            'message': '访客登记成功',
            'visitor': visitor.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'访客登记失败: {str(e)}'}), 500

# 访客签离
@api.route('/visitors/<int:visitor_id>/checkout', methods=['POST'])
def checkout_visitor(visitor_id):
    try:
        visitor = Visitor.query.get_or_404(visitor_id)

        if visitor.leave_time:
            return jsonify({'error': '该访客已签离'}), 400

        visitor.leave_time = datetime.utcnow().time()
        db.session.commit()

        return jsonify({
            'message': '访客签离成功',
            'visitor': visitor.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'访客签离失败: {str(e)}'}), 500

# 删除访客记录
@api.route('/visitors/<int:visitor_id>', methods=['DELETE'])
def delete_visitor(visitor_id):
    try:
        visitor = Visitor.query.get_or_404(visitor_id)
        db.session.delete(visitor)
        db.session.commit()
        return jsonify({'message': '访客记录删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除访客记录失败: {str(e)}'}), 500

# ==================== 维修报告API ====================

# 获取维修报告
@api.route('/maintenance', methods=['GET'])
def get_maintenance():
    try:
        status = request.args.get('status')
        
        query = Maintenance.query
        
        if status:
            query = query.filter(Maintenance.status == status)
        
        maintenance_reports = query.order_by(
            Maintenance.created_at.desc()
        ).limit(100).all()
        
        return jsonify([report.to_dict() for report in maintenance_reports])
        
    except Exception as e:
        return jsonify({'error': f'获取维修报告失败: {str(e)}'}), 500

# 添加维修报告
@api.route('/maintenance', methods=['POST'])
def add_maintenance():
    try:
        data = request.get_json()
        
        maintenance = Maintenance(
            room_id=data.get('room_id'),
            problem_description=data.get('problem_description'),
            priority=data.get('priority', 'medium'),
            reported_by=data.get('reported_by'),
            notes=data.get('notes')
        )
        
        db.session.add(maintenance)
        db.session.commit()
        
        return jsonify({
            'message': '维修报告提交成功',
            'maintenance': maintenance.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'提交维修报告失败: {str(e)}'}), 500

# 更新维修状态
@api.route('/maintenance/<int:maintenance_id>', methods=['PUT'])
def update_maintenance(maintenance_id):
    try:
        maintenance = Maintenance.query.get_or_404(maintenance_id)
        data = request.get_json()

        # 更新字段
        for field in ['status', 'assigned_to', 'completion_date', 'cost', 'notes', 'priority', 'problem_description']:
            if field in data:
                if field == 'completion_date' and data[field]:
                    maintenance.completion_date = datetime.strptime(data[field], '%Y-%m-%d').date()
                elif field == 'cost' and data[field]:
                    maintenance.cost = float(data[field])
                else:
                    setattr(maintenance, field, data[field])

        db.session.commit()

        return jsonify({
            'message': '维修状态更新成功',
            'maintenance': maintenance.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新维修状态失败: {str(e)}'}), 500

# 删除维修记录
@api.route('/maintenance/<int:maintenance_id>', methods=['DELETE'])
def delete_maintenance(maintenance_id):
    try:
        maintenance = Maintenance.query.get_or_404(maintenance_id)
        db.session.delete(maintenance)
        db.session.commit()
        return jsonify({'message': '维修记录删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除维修记录失败: {str(e)}'}), 500

# ==================== 费用管理API ====================

# 获取费用记录
@api.route('/fees', methods=['GET'])
def get_fees():
    try:
        status = request.args.get('status')
        
        query = Fee.query
        
        if status:
            query = query.filter(Fee.status == status)
        
        fees = query.order_by(Fee.due_date.desc()).limit(100).all()
        return jsonify([fee.to_dict() for fee in fees])
        
    except Exception as e:
        return jsonify({'error': f'获取费用记录失败: {str(e)}'}), 500

# 添加费用记录
@api.route('/fees', methods=['POST'])
def add_fee():
    try:
        data = request.get_json()
        
        fee = Fee(
            student_id=data.get('student_id'),
            fee_type=data.get('fee_type'),
            amount=float(data.get('amount')),
            due_date=datetime.strptime(data.get('due_date'), '%Y-%m-%d').date(),
            payment_method=data.get('payment_method'),
            remarks=data.get('remarks')
        )
        
        db.session.add(fee)
        db.session.commit()
        
        return jsonify({
            'message': '费用记录添加成功',
            'fee': fee.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'添加费用记录失败: {str(e)}'}), 500

# 缴费
@api.route('/fees/<int:fee_id>/pay', methods=['POST'])
def pay_fee(fee_id):
    try:
        data = request.get_json()
        fee = Fee.query.get_or_404(fee_id)
        
        if fee.status == 'paid':
            return jsonify({'error': '该费用已缴费'}), 400
        
        fee.status = 'paid'
        fee.paid_date = datetime.utcnow().date()
        fee.payment_method = data.get('payment_method')
        
        db.session.commit()
        
        return jsonify({
            'message': '缴费成功',
            'fee': fee.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'缴费失败: {str(e)}'}), 500

# 删除费用记录
@api.route('/fees/<int:fee_id>', methods=['DELETE'])
def delete_fee(fee_id):
    try:
        fee = Fee.query.get_or_404(fee_id)
        db.session.delete(fee)
        db.session.commit()
        return jsonify({'message': '费用记录删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除费用记录失败: {str(e)}'}), 500

# ==================== 通知公告API ====================

# 获取公告列表
@api.route('/announcements', methods=['GET'])
def get_announcements():
    try:
        status = request.args.get('status')
        query = Announcement.query
        if status:
            query = query.filter_by(status=status)
        announcements = query.order_by(
            Announcement.published_at.desc()
        ).limit(100).all()

        return jsonify([announcement.to_dict() for announcement in announcements])

    except Exception as e:
        return jsonify({'error': f'获取公告列表失败: {str(e)}'}), 500

# 添加公告
@api.route('/announcements', methods=['POST'])
def add_announcement():
    try:
        data = request.get_json()

        announcement = Announcement(
            title=data.get('title'),
            content=data.get('content'),
            type=data.get('type', 'general'),
            priority=data.get('priority', 'medium'),
            target_audience=data.get('target_audience', 'all'),
            created_by=data.get('created_by'),
            status=data.get('status', 'draft')
        )

        if data.get('published_at'):
            announcement.published_at = datetime.strptime(data['published_at'], '%Y-%m-%d')

        db.session.add(announcement)
        db.session.commit()

        return jsonify({
            'message': '公告添加成功',
            'announcement': announcement.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'添加公告失败: {str(e)}'}), 500

# 更新公告
@api.route('/announcements/<int:announcement_id>', methods=['PUT'])
def update_announcement(announcement_id):
    try:
        announcement = Announcement.query.get_or_404(announcement_id)
        data = request.get_json()

        for field in ['title', 'content', 'type', 'priority', 'target_audience', 'status']:
            if field in data:
                setattr(announcement, field, data[field])

        db.session.commit()

        return jsonify({
            'message': '公告更新成功',
            'announcement': announcement.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新公告失败: {str(e)}'}), 500

# 删除公告
@api.route('/announcements/<int:announcement_id>', methods=['DELETE'])
def delete_announcement(announcement_id):
    try:
        announcement = Announcement.query.get_or_404(announcement_id)
        db.session.delete(announcement)
        db.session.commit()
        return jsonify({'message': '公告删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除公告失败: {str(e)}'}), 500

# ==================== 统计API ====================

# 获取最近活动
@api.route('/recent-activities', methods=['GET'])
def get_recent_activities():
    try:
        # 获取最近的学生入住记录
        recent_accommodations = Accommodation.query.filter_by(status='current')\
            .order_by(Accommodation.created_at.desc())\
            .limit(5).all()
        
        # 获取最近的维修报告
        recent_maintenance = Maintenance.query.filter_by(status='reported')\
            .order_by(Maintenance.created_at.desc())\
            .limit(5).all()
        
        # 合并并排序所有活动
        activities = []
        
        # 添加入住活动
        for acc in recent_accommodations:
            activities.append({
                'type': 'checkin',
                'content': f'新学生{acc.student.name}入住 {acc.room.building.building_name}{acc.room.room_number}房间',
                'status': '新入住',
                'time': acc.created_at,
                'color': 'success'
            })
        
        # 添加维修报告活动
        for maint in recent_maintenance:
            activities.append({
                'type': 'maintenance',
                'content': f'提交维修报告 - {maint.room.building.building_name}{maint.room.room_number} {maint.problem_description[:20]}...',
                'status': '待处理',
                'time': maint.created_at,
                'color': 'warning'
            })
        
        # 按时间排序
        activities.sort(key=lambda x: x['time'], reverse=True)
        
        # 格式化时间并限制数量
        result = []
        for activity in activities[:10]:
            now = datetime.utcnow()
            diff = now - activity['time']
            minutes = int(diff.total_seconds() / 60)
            
            if minutes < 60:
                time_str = f'{minutes}分钟前'
            elif minutes < 1440:
                hours = int(minutes / 60)
                time_str = f'{hours}小时前'
            else:
                days = int(minutes / 1440)
                time_str = f'{days}天前'
            
            result.append({
                'content': activity['content'],
                'status': activity['status'],
                'time': time_str,
                'color': activity['color']
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': f'获取最近活动失败: {str(e)}'}), 500

# 获取系统统计信息
@api.route('/stats', methods=['GET'])
def get_stats():
    try:
        stats = {
            'students': {
                'total': Student.query.count(),
                'active': Student.query.filter_by(status='active').count()
            },
            'rooms': {
                'total': Room.query.count(),
                'available': Room.query.filter_by(status='available').count(),
                'full': Room.query.filter_by(status='full').count(),
                'maintenance': Room.query.filter_by(status='maintenance').count()
            },
            'accommodations': {
                'current': Accommodation.query.filter_by(status='current').count(),
                'total': Accommodation.query.count()
            },
            'maintenance': {
                'pending': Maintenance.query.filter_by(status='reported').count(),
                'in_progress': Maintenance.query.filter_by(status='in_progress').count(),
                'completed': Maintenance.query.filter_by(status='completed').count()
            },
            'fees': {
                'pending': Fee.query.filter_by(status='pending').count(),
                'overdue': Fee.query.filter_by(status='overdue').count(),
                'paid': Fee.query.filter_by(status='paid').count()
            }
        }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'error': f'获取统计信息失败: {str(e)}'}), 500

# 错误处理
@api.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@api.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': '服务器内部错误'}), 500