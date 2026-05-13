from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from config.config import Config
from models.models import User, Student, Mark, Attendance, AIFeedback
import sys
import os

# Add project root to path to import AI module
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(project_root)
from ai_model.predict import StudentRiskPredictor

ai_bp = Blueprint('ai', __name__)

# Database connection
engine = create_engine(Config.MYSQL_CONNECTION_STRING)
SessionLocal = sessionmaker(bind=engine)

# Initialize AI predictor
predictor = StudentRiskPredictor()

@ai_bp.route('/predict', methods=['POST'])
@jwt_required()
def predict_risk():
    """
    Predict student risk level based on attendance, marks, and GPA
    
    Input:
    {
        "attendance": 45,
        "marks": 50,
        "gpa": 2.0
    }
    
    Output:
    {
        "risk": "HIGH",
        "advice": "Improve attendance and study regularly"
    }
    """
    try:
        user_id = get_jwt_identity()
        session = SessionLocal()
        
        # Verify user is authorized (teacher, admin, or the student themselves)
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['attendance', 'marks']
        for field in required_fields:
            if field not in data:
                session.close()
                return jsonify({'error': f'{field} is required'}), 400
        
        attendance = float(data['attendance'])
        marks = float(data['marks'])
        gpa = float(data.get('gpa', 0))
        
        # Validate input ranges
        if not (0 <= attendance <= 100):
            session.close()
            return jsonify({'error': 'Attendance must be between 0 and 100'}), 400
        
        if not (0 <= marks <= 100):
            session.close()
            return jsonify({'error': 'Marks must be between 0 and 100'}), 400
        
        if not (0 <= gpa <= 4.0):
            session.close()
            return jsonify({'error': 'GPA must be between 0 and 4.0'}), 400
        
        # Use AI predictor
        result = predictor.predict_risk(attendance, marks, gpa)
        
        session.close()
        
        return jsonify({
            'risk': result['risk_level'],
            'advice': result['advice'],
            'risk_score': result['risk_score'],
            'attendance_score': result['attendance_score'],
            'marks_score': result['marks_score'],
            'gpa_score': result['gpa_score']
        }), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/student/<int:student_id>/predict', methods=['POST'])
@jwt_required()
def predict_student_risk(student_id):
    """
    Predict risk for a specific student using their actual data from the database
    
    This endpoint calculates attendance, marks, and GPA from the database
    and then uses the AI model to predict risk level.
    """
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
        
        # Get student
        student = session.query(Student).filter(Student.id == student_id).first()
        if not student:
            session.close()
            return jsonify({'error': 'Student not found'}), 404
        
        # Calculate GPA from marks
        marks = session.query(Mark).filter(Mark.student_id == student_id).all()
        total_marks = sum(float(m.marks_obtained) for m in marks)
        total_max = sum(float(m.max_marks) for m in marks)
        marks_percentage = (total_marks / total_max * 100) if total_max > 0 else 0.0
        gpa = (total_marks / total_max * 4.0) if total_max > 0 else 0.0
        
        # Calculate attendance percentage
        attendance_records = session.query(Attendance).filter(Attendance.student_id == student_id).all()
        present_count = sum(1 for a in attendance_records if a.status == 'present')
        attendance_percentage = (present_count / len(attendance_records) * 100) if attendance_records else 0.0
        
        # Use AI predictor
        result = predictor.predict_risk(attendance_percentage, marks_percentage, gpa)
        
        # Save feedback to database
        new_feedback = AIFeedback(
            student_id=student_id,
            risk_level=result['risk_level'],
            advice=result['advice'],
            attendance_score=result['attendance_score'],
            marks_score=result['marks_score'],
            gpa_score=result['gpa_score']
        )
        session.add(new_feedback)
        session.commit()
        
        # Get the ID before closing session
        feedback_id = new_feedback.id
        session.close()
        
        return jsonify({
            'risk': result['risk_level'],
            'advice': result['advice'],
            'risk_score': result['risk_score'],
            'attendance_score': result['attendance_score'],
            'marks_score': result['marks_score'],
            'gpa_score': result['gpa_score'],
            'feedback_id': feedback_id
        }), 200
        
    except Exception as e:
        session = SessionLocal()
        session.rollback()
        session.close()
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/student/<int:student_id>/feedback', methods=['GET'])
@jwt_required()
def get_student_feedback(student_id):
    """
    Get all AI feedback for a specific student
    """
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
        
        # Get feedback
        feedbacks = session.query(AIFeedback).filter(
            AIFeedback.student_id == student_id
        ).order_by(AIFeedback.created_at.desc()).all()
        
        feedback_data = []
        for feedback in feedbacks:
            feedback_data.append({
                'id': feedback.id,
                'risk_level': feedback.risk_level,
                'advice': feedback.advice,
                'attendance_score': float(feedback.attendance_score) if feedback.attendance_score else None,
                'marks_score': float(feedback.marks_score) if feedback.marks_score else None,
                'gpa_score': float(feedback.gpa_score) if feedback.gpa_score else None,
                'created_at': str(feedback.created_at)
            })
        
        session.close()
        
        return jsonify({'feedbacks': feedback_data}), 200
        
    except Exception as e:
        session = SessionLocal()
        session.close()
        return jsonify({'error': str(e)}), 500
