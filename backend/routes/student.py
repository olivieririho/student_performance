from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, func
from config.config import Config
from models.models import User, Student, Mark, Subject, Attendance, AIFeedback
from datetime import datetime

student_bp = Blueprint('student', __name__)

# Database connection
engine = create_engine(Config.MYSQL_CONNECTION_STRING)
SessionLocal = sessionmaker(bind=engine)

@student_bp.route('/<int:user_id>/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard(user_id):
    try:
        current_user_id = int(get_jwt_identity())
        session = SessionLocal()
        
        # Verify user is the student or is a teacher/admin
        user = session.query(User).filter(User.id == current_user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        if user.role == 'student':
            if current_user_id != user_id:
                session.close()
                return jsonify({'error': 'Unauthorized access'}), 403
        elif user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get student information
        student = session.query(Student).filter(Student.user_id == user_id).first()
        if not student:
            session.close()
            return jsonify({'error': 'Student not found'}), 404
        
        # Calculate GPA
        marks = session.query(Mark).filter(Mark.student_id == student_id).all()
        total_marks = sum(float(m.marks_obtained) for m in marks)
        total_max = sum(float(m.max_marks) for m in marks)
        gpa = (total_marks / total_max * 4.0) if total_max > 0 else 0.0
        
        # Calculate attendance percentage
        attendance_records = session.query(Attendance).filter(Attendance.student_id == student_id).all()
        present_count = sum(1 for a in attendance_records if a.status == 'present')
        attendance_percentage = (present_count / len(attendance_records) * 100) if attendance_records else 0.0
        
        # Get latest AI feedback
        latest_feedback = session.query(AIFeedback).filter(
            AIFeedback.student_id == student_id
        ).order_by(AIFeedback.created_at.desc()).first()
        
        # Prepare response data before closing session
        response_data = {
            'student': {
                'id': student.id,
                'student_id': student.student_id,
                'name': student.user.name,
                'email': student.user.email
            },
            'gpa': round(gpa, 2),
            'attendance_percentage': round(attendance_percentage, 2),
            'total_subjects': len(set(m.subject_id for m in marks)),
            'total_exams': len(marks),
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

@student_bp.route('/<int:student_id>/performance', methods=['GET'])
@jwt_required()
def get_performance(student_id):
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify access
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user_id).first()
            if not student or student.id != student_id:
                session.close()
                return jsonify({'error': 'Unauthorized access'}), 403
        elif user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get marks with subject information
        marks = session.query(Mark).join(Subject).filter(
            Mark.student_id == student_id
        ).all()
        
        marks_data = []
        for mark in marks:
            marks_data.append({
                'id': mark.id,
                'subject': {
                    'id': mark.subject.id,
                    'name': mark.subject.name,
                    'code': mark.subject.code,
                    'credits': mark.subject.credits
                },
                'exam_type': mark.exam_type,
                'marks_obtained': float(mark.marks_obtained),
                'max_marks': float(mark.max_marks),
                'percentage': round(float(mark.marks_obtained) / float(mark.max_marks) * 100, 2),
                'semester': mark.semester,
                'exam_date': str(mark.exam_date) if mark.exam_date else None
            })
        
        response_data = {'marks': marks_data}
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@student_bp.route('/<int:student_id>/attendance', methods=['GET'])
@jwt_required()
def get_attendance(student_id):
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify access
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user_id).first()
            if not student or student.id != student_id:
                session.close()
                return jsonify({'error': 'Unauthorized access'}), 403
        elif user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get attendance records
        attendance_records = session.query(Attendance).join(Subject).filter(
            Attendance.student_id == student_id
        ).order_by(Attendance.date.desc()).all()
        
        attendance_data = []
        for record in attendance_records:
            attendance_data.append({
                'id': record.id,
                'subject': {
                    'id': record.subject.id,
                    'name': record.subject.name,
                    'code': record.subject.code
                },
                'date': str(record.date),
                'status': record.status,
                'remarks': record.remarks
            })
        
        # Calculate attendance summary by subject
        subject_attendance = {}
        for record in attendance_records:
            subject_id = record.subject.id
            if subject_id not in subject_attendance:
                subject_attendance[subject_id] = {
                    'subject_name': record.subject.name,
                    'subject_code': record.subject.code,
                    'present': 0,
                    'absent': 0,
                    'late': 0,
                    'total': 0
                }
            subject_attendance[subject_id][record.status] += 1
            subject_attendance[subject_id]['total'] += 1
            subject_attendance[subject_id]['percentage'] = round(
                subject_attendance[subject_id]['present'] / subject_attendance[subject_id]['total'] * 100, 2
            )
        
        response_data = {
            'attendance_records': attendance_data,
            'summary': list(subject_attendance.values())
        }
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@student_bp.route('/<int:student_id>/feedback', methods=['GET'])
@jwt_required()
def get_feedback(student_id):
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify access
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user_id).first()
            if not student or student.id != student_id:
                session.close()
                return jsonify({'error': 'Unauthorized access'}), 403
        elif user.role not in ['teacher', 'admin']:
            session.close()
            return jsonify({'error': 'Unauthorized access'}), 403
        
        # Get all AI feedback
        feedbacks = session.query(AIFeedback).filter(
            AIFeedback.student_id == student_id
        ).order_by(AIFeedback.created_at.desc()).all()
        
        feedback_data = []
        for feedback in feedbacks:
            feedback_data.append({
                'id': feedback.id,
                'risk_level': feedback.risk_level,
                'advice': feedback.advice,
                'student_response': feedback.student_response,
                'response_date': str(feedback.response_date) if feedback.response_date else None,
                'attendance_score': float(feedback.attendance_score) if feedback.attendance_score else None,
                'marks_score': float(feedback.marks_score) if feedback.marks_score else None,
                'gpa_score': float(feedback.gpa_score) if feedback.gpa_score else None,
                'created_at': str(feedback.created_at)
            })
        
        response_data = {'feedbacks': feedback_data}
        session.close()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@student_bp.route('/<int:student_id>/feedback/<int:feedback_id>/respond', methods=['POST'])
@jwt_required()
def respond_to_feedback(student_id, feedback_id):
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify access
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        if user.role == 'student':
            student = session.query(Student).filter(Student.user_id == user_id).first()
            if not student or student.id != student_id:
                session.close()
                return jsonify({'error': 'Unauthorized access'}), 403
        else:
            session.close()
            return jsonify({'error': 'Only students can respond to feedback'}), 403
        
        # Get the feedback
        feedback = session.query(AIFeedback).filter(
            AIFeedback.id == feedback_id,
            AIFeedback.student_id == student_id
        ).first()
        
        if not feedback:
            session.close()
            return jsonify({'error': 'Feedback not found'}), 404
        
        # Update the feedback with student response
        data = request.get_json()
        feedback.student_response = data.get('response')
        feedback.response_date = datetime.utcnow()
        
        session.commit()
        session.close()
        
        return jsonify({'message': 'Response saved successfully'}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500
