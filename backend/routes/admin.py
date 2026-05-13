from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from config.config import Config
from models.models import User, Student, Teacher, Subject
import bcrypt

admin_bp = Blueprint('admin', __name__)

# Database connection
engine = create_engine(Config.MYSQL_CONNECTION_STRING)
SessionLocal = sessionmaker(bind=engine)

def verify_admin(user_id):
    session = SessionLocal()
    user = session.query(User).filter(User.id == user_id).first()
    session.close()
    return user and user.role == 'admin'

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    try:
        user_id = get_jwt_identity()
        
        if not verify_admin(user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        session = SessionLocal()
        users = session.query(User).all()
        
        users_data = []
        for user in users:
            users_data.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'created_at': str(user.created_at)
            })
        
        session.close()
        
        return jsonify({'users': users_data}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        session = SessionLocal()
        user = session.query(User).filter(User.id == user_id).first()
        
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        user_data = {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'created_at': str(user.created_at),
            'updated_at': str(user.updated_at)
        }
        
        # Add role-specific information
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user.id).first()
            if student:
                user_data['student_id'] = student.student_id
                user_data['date_of_birth'] = str(student.date_of_birth) if student.date_of_birth else None
                user_data['enrollment_date'] = str(student.enrollment_date) if student.enrollment_date else None
        elif user.role == 'teacher':
            teacher = session.query(Teacher).filter(Teacher.user_id == user.id).first()
            if teacher:
                user_data['teacher_id'] = teacher.teacher_id
                user_data['department'] = teacher.department
                user_data['hire_date'] = str(teacher.hire_date) if teacher.hire_date else None
        
        response_data = {'user': user_data}
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users', methods=['POST'])
@jwt_required()
def create_user():
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        session = SessionLocal()
        
        # Validate required fields
        required_fields = ['name', 'email', 'password', 'role']
        for field in required_fields:
            if field not in data:
                session.close()
                return jsonify({'error': f'{field} is required'}), 400
        
        name = data['name']
        email = data['email'].lower()
        password = data['password']
        role = data['role'].lower()
        
        # Validate role
        if role not in ['student', 'teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Invalid role'}), 400
        
        # Check if user already exists
        existing_user = session.query(User).filter(User.email == email).first()
        if existing_user:
            session.close()
            return jsonify({'error': 'User with this email already exists'}), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Create user
        new_user = User(
            name=name,
            email=email,
            password=hashed_password,
            role=role
        )
        session.add(new_user)
        session.flush()
        
        # Create role-specific record
        if role == 'student':
            student_id = data.get('student_id', f'S{new_user.id:04d}')
            new_student = Student(
                user_id=new_user.id,
                student_id=student_id,
                date_of_birth=data.get('date_of_birth')
            )
            session.add(new_student)
        elif role == 'teacher':
            teacher_id = data.get('teacher_id', f'T{new_user.id:04d}')
            new_teacher = Teacher(
                user_id=new_user.id,
                teacher_id=teacher_id,
                department=data.get('department')
            )
            session.add(new_teacher)
        
        session.commit()
        session.close()
        
        return jsonify({'message': 'User created successfully', 'user_id': new_user.id}), 201
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        session = SessionLocal()
        
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        # Update user fields
        if 'name' in data:
            user.name = data['name']
        if 'email' in data:
            user.email = data['email'].lower()
        if 'password' in data:
            user.password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        if 'role' in data:
            if data['role'].lower() not in ['student', 'teacher', 'admin']:
                session.close()
                return jsonify({'error': 'Invalid role'}), 400
            user.role = data['role'].lower()
        
        session.commit()
        session.close()
        
        return jsonify({'message': 'User updated successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        if current_user_id == user_id:
            return jsonify({'error': 'Cannot delete your own account'}), 400
        
        session = SessionLocal()
        user = session.query(User).filter(User.id == user_id).first()
        
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        session.delete(user)
        session.commit()
        session.close()
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/subjects', methods=['GET'])
@jwt_required()
def get_subjects():
    try:
        current_user_id = get_jwt_identity()
        
        # Allow both admins and teachers to view subjects
        session = SessionLocal()
        user = session.query(User).filter(User.id == current_user_id).first()
        if not user or user.role not in ['admin', 'teacher']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        session.close()
        
        session = SessionLocal()
        subjects = session.query(Subject).all()
        
        subjects_data = []
        for subject in subjects:
            subjects_data.append({
                'id': subject.id,
                'name': subject.name,
                'code': subject.code,
                'credits': subject.credits,
                'description': subject.description
            })
        
        session.close()
        
        return jsonify({'subjects': subjects_data}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/subjects', methods=['POST'])
@jwt_required()
def create_subject():
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        session = SessionLocal()
        
        # Validate required fields
        required_fields = ['name', 'code']
        for field in required_fields:
            if field not in data:
                session.close()
                return jsonify({'error': f'{field} is required'}), 400
        
        name = data['name']
        code = data['code']
        credits = data.get('credits', 3)
        description = data.get('description')
        
        # Check if subject code already exists
        existing_subject = session.query(Subject).filter(Subject.code == code).first()
        if existing_subject:
            session.close()
            return jsonify({'error': 'Subject with this code already exists'}), 400
        
        # Create subject
        new_subject = Subject(
            name=name,
            code=code,
            credits=credits,
            description=description
        )
        session.add(new_subject)
        session.commit()
        
        # Get the ID before closing session
        subject_id = new_subject.id
        session.close()
        
        return jsonify({'message': 'Subject created successfully', 'subject_id': subject_id}), 201
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/subjects/<int:subject_id>', methods=['PUT'])
@jwt_required()
def update_subject(subject_id):
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        session = SessionLocal()
        
        subject = session.query(Subject).filter(Subject.id == subject_id).first()
        if not subject:
            session.close()
            return jsonify({'error': 'Subject not found'}), 404
        
        # Update subject fields
        if 'name' in data:
            subject.name = data['name']
        if 'code' in data:
            subject.code = data['code']
        if 'credits' in data:
            subject.credits = data['credits']
        if 'description' in data:
            subject.description = data['description']
        
        session.commit()
        session.close()
        
        return jsonify({'message': 'Subject updated successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/subjects/<int:subject_id>', methods=['DELETE'])
@jwt_required()
def delete_subject(subject_id):
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        session = SessionLocal()
        subject = session.query(Subject).filter(Subject.id == subject_id).first()
        
        if not subject:
            session.close()
            return jsonify({'error': 'Subject not found'}), 404
        
        session.delete(subject)
        session.commit()
        session.close()
        
        return jsonify({'message': 'Subject deleted successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_admin_dashboard():
    try:
        current_user_id = get_jwt_identity()
        
        if not verify_admin(current_user_id):
            return jsonify({'error': 'Unauthorized access'}), 403
        
        session = SessionLocal()
        
        # Get statistics
        total_users = session.query(User).count()
        total_students = session.query(Student).count()
        total_teachers = session.query(Teacher).count()
        total_subjects = session.query(Subject).count()
        
        session.close()
        
        return jsonify({
            'stats': {
                'total_users': total_users,
                'total_students': total_students,
                'total_teachers': total_teachers,
                'total_subjects': total_subjects
            }
        }), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500
