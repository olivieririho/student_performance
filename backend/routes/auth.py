from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from config.config import Config
from models.models import User, Student, Teacher
import bcrypt
import re

auth_bp = Blueprint('auth', __name__)

# Database connection
engine = create_engine(Config.MYSQL_CONNECTION_STRING)
SessionLocal = sessionmaker(bind=engine)

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    return len(password) >= 6

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'password', 'role']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        name = data['name']
        email = data['email'].lower()
        password = data['password']
        role = data['role'].lower()
        
        # Validate role
        if role not in ['student', 'teacher', 'admin']:
            return jsonify({'error': 'Invalid role. Must be student, teacher, or admin'}), 400
        
        # Validate email format
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate password
        if not validate_password(password):
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
        # Create database session
        session = SessionLocal()
        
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
        session.flush()  # Get the user ID
        
        # Create role-specific record
        if role == 'student':
            student_id = data.get('student_id', f'S{new_user.id:04d}')
            registration_number = data.get('registration_number')
            new_student = Student(
                user_id=new_user.id,
                student_id=student_id,
                registration_number=registration_number,
                date_of_birth=data.get('date_of_birth')
            )
            session.add(new_student)
        elif role == 'teacher':
            teacher_id = data.get('teacher_id', f'T{new_user.id:04d}')
            registration_number = data.get('registration_number')
            new_teacher = Teacher(
                user_id=new_user.id,
                teacher_id=teacher_id,
                registration_number=registration_number,
                department=data.get('department')
            )
            session.add(new_teacher)
        
        session.commit()
        session.close()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': {
                'id': new_user.id,
                'name': new_user.name,
                'email': new_user.email,
                'role': new_user.role
            }
        }), 201
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password are required'}), 400
        
        email = data['email'].lower()
        password = data['password']
        
        # Create database session
        session = SessionLocal()
        
        # Find user
        user = session.query(User).filter(User.email == email).first()
        
        if not user:
            session.close()
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
            session.close()
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Create JWT token - identity must be a string
        access_token = create_access_token(identity=str(user.id))
        
        # Get role-specific ID
        role_specific_id = None
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user.id).first()
            role_specific_id = student.student_id if student else None
        elif user.role == 'teacher':
            teacher = session.query(Teacher).filter(Teacher.user_id == user.id).first()
            role_specific_id = teacher.teacher_id if teacher else None
        
        # Prepare response data before closing session
        response_data = {
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                'role_specific_id': role_specific_id
            }
        }
        
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        user = session.query(User).filter(User.id == user_id).first()
        
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        # Get role-specific information
        role_info = {}
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user.id).first()
            role_info = {
                'student_id': student.student_id,
                'enrollment_date': str(student.enrollment_date) if student.enrollment_date else None
            } if student else {}
        elif user.role == 'teacher':
            teacher = session.query(Teacher).filter(Teacher.user_id == user.id).first()
            role_info = {
                'teacher_id': teacher.teacher_id,
                'department': teacher.department
            } if teacher else {}
        
        # Prepare response data before closing session
        response_data = {
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role,
                **role_info
            }
        }
        
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500
