from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from config.config import Config
from models.models import User, Teacher, Student, Mark, Subject, Attendance
from datetime import datetime

teacher_bp = Blueprint('teacher', __name__)

# Database connection
engine = create_engine(Config.MYSQL_CONNECTION_STRING)
SessionLocal = sessionmaker(bind=engine)

@teacher_bp.route('/marks', methods=['POST'])
@jwt_required()
def add_marks():
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role != 'teacher':
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        teacher = session.query(Teacher).filter(Teacher.user_id == user_id).first()
        if not teacher:
            session.close()
            return jsonify({'error': 'Teacher record not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['student_id', 'subject_id', 'exam_type', 'marks_obtained', 'max_marks']
        for field in required_fields:
            if field not in data:
                session.close()
                return jsonify({'error': f'{field} is required'}), 400
        
        student_id = data['student_id']
        subject_id = data['subject_id']
        exam_type = data['exam_type']
        marks_obtained = float(data['marks_obtained'])
        max_marks = float(data['max_marks'])
        semester = data.get('semester')
        exam_date = data.get('exam_date')
        
        # Validate marks
        if marks_obtained < 0 or marks_obtained > max_marks:
            session.close()
            return jsonify({'error': 'Marks obtained cannot be negative or greater than max marks'}), 400
        
        if max_marks <= 0:
            session.close()
            return jsonify({'error': 'Max marks must be positive'}), 400
        
        # Check if student exists
        student = session.query(Student).filter(Student.id == student_id).first()
        if not student:
            session.close()
            return jsonify({'error': 'Student not found'}), 404
        
        # Check if subject exists
        subject = session.query(Subject).filter(Subject.id == subject_id).first()
        if not subject:
            session.close()
            return jsonify({'error': 'Subject not found'}), 404
        
        # Check for duplicate record
        existing_mark = session.query(Mark).filter(
            Mark.student_id == student_id,
            Mark.subject_id == subject_id,
            Mark.exam_type == exam_type,
            Mark.semester == semester
        ).first()
        
        if existing_mark:
            # Update existing record
            existing_mark.marks_obtained = marks_obtained
            existing_mark.max_marks = max_marks
            existing_mark.exam_date = datetime.strptime(exam_date, '%Y-%m-%d') if exam_date else None
            session.commit()
            session.close()
            return jsonify({'message': 'Marks updated successfully'}), 200
        
        # Create new mark record
        new_mark = Mark(
            student_id=student_id,
            subject_id=subject_id,
            teacher_id=teacher.id,
            exam_type=exam_type,
            marks_obtained=marks_obtained,
            max_marks=max_marks,
            semester=semester,
            exam_date=datetime.strptime(exam_date, '%Y-%m-%d') if exam_date else None
        )
        session.add(new_mark)
        session.commit()
        session.close()
        
        return jsonify({'message': 'Marks added successfully'}), 201
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/attendance', methods=['POST'])
@jwt_required()
def mark_attendance():
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role != 'teacher':
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['student_id', 'subject_id', 'date', 'status']
        for field in required_fields:
            if field not in data:
                session.close()
                return jsonify({'error': f'{field} is required'}), 400
        
        student_id = data['student_id']
        subject_id = data['subject_id']
        date = data['date']
        status = data['status'].lower()
        remarks = data.get('remarks')
        
        # Validate status
        if status not in ['present', 'absent', 'late']:
            session.close()
            return jsonify({'error': 'Status must be present, absent, or late'}), 400
        
        # Check if student exists
        student = session.query(Student).filter(Student.id == student_id).first()
        if not student:
            session.close()
            return jsonify({'error': 'Student not found'}), 404
        
        # Check if subject exists
        subject = session.query(Subject).filter(Subject.id == subject_id).first()
        if not subject:
            session.close()
            return jsonify({'error': 'Subject not found'}), 404
        
        # Check for duplicate record
        existing_attendance = session.query(Attendance).filter(
            Attendance.student_id == student_id,
            Attendance.subject_id == subject_id,
            Attendance.date == datetime.strptime(date, '%Y-%m-%d').date()
        ).first()
        
        if existing_attendance:
            # Update existing record
            existing_attendance.status = status
            existing_attendance.remarks = remarks
            session.commit()
            session.close()
            return jsonify({'message': 'Attendance updated successfully'}), 200
        
        # Create new attendance record
        new_attendance = Attendance(
            student_id=student_id,
            subject_id=subject_id,
            date=datetime.strptime(date, '%Y-%m-%d').date(),
            status=status,
            remarks=remarks
        )
        session.add(new_attendance)
        session.commit()
        session.close()
        
        return jsonify({'message': 'Attendance marked successfully'}), 201
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/attendance/batch', methods=['POST'])
@jwt_required()
def mark_batch_attendance():
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role != 'teacher':
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        if 'attendance_records' not in data:
            session.close()
            return jsonify({'error': 'attendance_records is required'}), 400
        
        attendance_records = data['attendance_records']
        
        if not isinstance(attendance_records, list):
            session.close()
            return jsonify({'error': 'attendance_records must be an array'}), 400
        
        created_count = 0
        updated_count = 0
        
        for record in attendance_records:
            student_id = record.get('student_id')
            subject_id = record.get('subject_id')
            date = record.get('date')
            status = record.get('status', '').lower()
            remarks = record.get('remarks')
            
            # Validate required fields
            if not all([student_id, subject_id, date, status]):
                continue
            
            # Validate status
            if status not in ['present', 'absent', 'late']:
                continue
            
            # Check for duplicate record
            existing_attendance = session.query(Attendance).filter(
                Attendance.student_id == student_id,
                Attendance.subject_id == subject_id,
                Attendance.date == datetime.strptime(date, '%Y-%m-%d').date()
            ).first()
            
            if existing_attendance:
                existing_attendance.status = status
                existing_attendance.remarks = remarks
                updated_count += 1
            else:
                new_attendance = Attendance(
                    student_id=student_id,
                    subject_id=subject_id,
                    date=datetime.strptime(date, '%Y-%m-%d').date(),
                    status=status,
                    remarks=remarks
                )
                session.add(new_attendance)
                created_count += 1
        
        session.commit()
        session.close()
        
        return jsonify({
            'message': 'Batch attendance processed successfully',
            'created': created_count,
            'updated': updated_count
        }), 201
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/students', methods=['GET'])
@jwt_required()
def get_students():
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get all students
        students = session.query(Student).join(User).all()
        
        students_data = []
        for student in students:
            students_data.append({
                'id': student.id,
                'student_id': student.student_id,
                'name': student.user.name,
                'email': student.user.email,
                'enrollment_date': str(student.enrollment_date) if student.enrollment_date else None
            })
        
        session.close()
        
        return jsonify({
            'students': students_data
        }), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/marks', methods=['GET'])
@jwt_required()
def get_marks():
    """View marks list with optional filters by student_id and subject_id"""
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get query parameters for filtering
        student_id = request.args.get('student_id', type=int)
        subject_id = request.args.get('subject_id', type=int)
        
        # Build query with filters
        query = session.query(Mark)
        if student_id:
            query = query.filter(Mark.student_id == student_id)
        if subject_id:
            query = query.filter(Mark.subject_id == subject_id)
        
        marks = query.all()
        
        marks_data = []
        for mark in marks:
            marks_data.append({
                'id': mark.id,
                'student_id': mark.student_id,
                'student_name': mark.student.user.name,
                'subject_id': mark.subject_id,
                'subject_name': mark.subject.name,
                'subject_code': mark.subject.code,
                'exam_type': mark.exam_type,
                'marks_obtained': float(mark.marks_obtained),
                'max_marks': float(mark.max_marks),
                'percentage': round(float(mark.marks_obtained) / float(mark.max_marks) * 100, 2),
                'semester': mark.semester,
                'exam_date': str(mark.exam_date) if mark.exam_date else None,
                'teacher_id': mark.teacher_id
            })
        
        session.close()
        return jsonify({'marks': marks_data}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/marks/<int:mark_id>', methods=['PUT'])
@jwt_required()
def update_mark(mark_id):
    """Update a specific mark record"""
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get the mark record
        mark = session.query(Mark).filter(Mark.id == mark_id).first()
        if not mark:
            session.close()
            return jsonify({'error': 'Mark record not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'marks_obtained' in data:
            marks_obtained = float(data['marks_obtained'])
            if marks_obtained < 0 or marks_obtained > mark.max_marks:
                session.close()
                return jsonify({'error': 'Marks obtained cannot be negative or greater than max marks'}), 400
            mark.marks_obtained = marks_obtained
        
        if 'max_marks' in data:
            max_marks = float(data['max_marks'])
            if max_marks <= 0:
                session.close()
                return jsonify({'error': 'Max marks must be positive'}), 400
            mark.max_marks = max_marks
        
        if 'exam_type' in data:
            mark.exam_type = data['exam_type']
        
        if 'semester' in data:
            mark.semester = data['semester']
        
        if 'exam_date' in data:
            mark.exam_date = datetime.strptime(data['exam_date'], '%Y-%m-%d') if data['exam_date'] else None
        
        session.commit()
        session.close()
        
        return jsonify({'message': 'Mark updated successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/marks/<int:mark_id>', methods=['DELETE'])
@jwt_required()
def delete_mark(mark_id):
    """Delete a specific mark record"""
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get the mark record
        mark = session.query(Mark).filter(Mark.id == mark_id).first()
        if not mark:
            session.close()
            return jsonify({'error': 'Mark record not found'}), 404
        
        session.delete(mark)
        session.commit()
        session.close()
        
        return jsonify({'message': 'Mark deleted successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/attendance', methods=['GET'])
@jwt_required()
def get_attendance():
    """View attendance list with optional filters by student_id, subject_id, or date"""
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get query parameters for filtering
        student_id = request.args.get('student_id', type=int)
        subject_id = request.args.get('subject_id', type=int)
        date = request.args.get('date')
        
        # Build query with filters
        query = session.query(Attendance)
        if student_id:
            query = query.filter(Attendance.student_id == student_id)
        if subject_id:
            query = query.filter(Attendance.subject_id == subject_id)
        if date:
            query = query.filter(Attendance.date == datetime.strptime(date, '%Y-%m-%d').date())
        
        attendance_records = query.order_by(Attendance.date.desc()).all()
        
        attendance_data = []
        for record in attendance_records:
            attendance_data.append({
                'id': record.id,
                'student_id': record.student_id,
                'student_name': record.student.user.name,
                'subject_id': record.subject_id,
                'subject_name': record.subject.name,
                'subject_code': record.subject.code,
                'date': str(record.date),
                'status': record.status,
                'remarks': record.remarks
            })
        
        session.close()
        return jsonify({'attendance': attendance_data}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/attendance/<int:attendance_id>', methods=['DELETE'])
@jwt_required()
def delete_attendance(attendance_id):
    """Delete a specific attendance record"""
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get the attendance record
        attendance = session.query(Attendance).filter(Attendance.id == attendance_id).first()
        if not attendance:
            session.close()
            return jsonify({'error': 'Attendance record not found'}), 404
        
        session.delete(attendance)
        session.commit()
        session.close()
        
        return jsonify({'message': 'Attendance deleted successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/students/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student_details(student_id):
    """View specific student with performance data (marks, attendance %, GPA)"""
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher or admin
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get student
        student = session.query(Student).filter(Student.id == student_id).first()
        if not student:
            session.close()
            return jsonify({'error': 'Student not found'}), 404
        
        # Calculate GPA
        marks = session.query(Mark).filter(Mark.student_id == student_id).all()
        total_marks = sum(float(m.marks_obtained) for m in marks)
        total_max = sum(float(m.max_marks) for m in marks)
        gpa = (total_marks / total_max * 4.0) if total_max > 0 else 0.0
        marks_percentage = (total_marks / total_max * 100) if total_max > 0 else 0.0
        
        # Calculate attendance percentage
        attendance_records = session.query(Attendance).filter(Attendance.student_id == student_id).all()
        present_count = sum(1 for a in attendance_records if a.status == 'present')
        attendance_percentage = (present_count / len(attendance_records) * 100) if attendance_records else 0.0
        
        # Get marks by subject
        marks_by_subject = {}
        for mark in marks:
            subject_name = mark.subject.name
            if subject_name not in marks_by_subject:
                marks_by_subject[subject_name] = []
            marks_by_subject[subject_name].append({
                'exam_type': mark.exam_type,
                'marks_obtained': float(mark.marks_obtained),
                'max_marks': float(mark.max_marks),
                'percentage': round(float(mark.marks_obtained) / float(mark.max_marks) * 100, 2)
            })
        
        # Get latest AI feedback
        from models.models import AIFeedback
        latest_feedback = session.query(AIFeedback).filter(
            AIFeedback.student_id == student_id
        ).order_by(AIFeedback.created_at.desc()).first()
        
        response_data = {
            'student': {
                'id': student.id,
                'student_id': student.student_id,
                'name': student.user.name,
                'email': student.user.email,
                'enrollment_date': str(student.enrollment_date) if student.enrollment_date else None
            },
            'performance': {
                'gpa': round(gpa, 2),
                'marks_percentage': round(marks_percentage, 2),
                'attendance_percentage': round(attendance_percentage, 2),
                'total_exams': len(marks),
                'total_attendance_records': len(attendance_records)
            },
            'marks_by_subject': marks_by_subject,
            'latest_feedback': {
                'risk_level': latest_feedback.risk_level,
                'advice': latest_feedback.advice
            } if latest_feedback else None
        }
        
        session.close()
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_teacher_dashboard():
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is a teacher
        user = session.query(User).filter(User.id == user_id).first()
        if not user or user.role != 'teacher':
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        teacher = session.query(Teacher).filter(Teacher.user_id == user_id).first()
        if not teacher:
            session.close()
            return jsonify({'error': 'Teacher record not found'}), 404
        
        # Get total students
        total_students = session.query(Student).count()
        
        # Get total subjects
        total_subjects = session.query(Subject).count()
        
        # Get total marks entered by this teacher
        total_marks_entered = session.query(Mark).filter(Mark.teacher_id == teacher.id).count()
        
        # Prepare response data before closing session
        response_data = {
            'teacher': {
                'id': teacher.id,
                'teacher_id': teacher.teacher_id,
                'name': teacher.user.name,
                'email': teacher.user.email,
                'department': teacher.department
            },
            'stats': {
                'total_students': total_students,
                'total_subjects': total_subjects,
                'total_marks_entered': total_marks_entered
            }
        }
        
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500
