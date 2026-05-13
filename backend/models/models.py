from sqlalchemy import Column, Integer, String, Date, Enum, Text, ForeignKey, TIMESTAMP
from sqlalchemy.types import Numeric
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(Enum('student', 'teacher', 'admin'), nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    student = relationship("Student", back_populates="user", uselist=False)
    teacher = relationship("Teacher", back_populates="user", uselist=False)

class Student(Base):
    __tablename__ = 'students'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    student_id = Column(String(20), unique=True, nullable=False)
    registration_number = Column(String(30), unique=True)
    date_of_birth = Column(Date)
    enrollment_date = Column(Date)
    
    user = relationship("User", back_populates="student")
    marks = relationship("Mark", back_populates="student")
    attendance_records = relationship("Attendance", back_populates="student")
    ai_feedbacks = relationship("AIFeedback", back_populates="student")

class Teacher(Base):
    __tablename__ = 'teachers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    teacher_id = Column(String(20), unique=True, nullable=False)
    registration_number = Column(String(30), unique=True)
    department = Column(String(100))
    hire_date = Column(Date)
    
    user = relationship("User", back_populates="teacher")
    marks = relationship("Mark", back_populates="teacher")

class Subject(Base):
    __tablename__ = 'subjects'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    credits = Column(Integer, default=3)
    description = Column(Text)
    
    marks = relationship("Mark", back_populates="subject")
    attendance_records = relationship("Attendance", back_populates="subject")

class Mark(Base):
    __tablename__ = 'marks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    subject_id = Column(Integer, ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    teacher_id = Column(Integer, ForeignKey('teachers.id', ondelete='CASCADE'), nullable=False)
    exam_type = Column(String(50), nullable=False)
    marks_obtained = Column(Numeric(5, 2), nullable=False)
    max_marks = Column(Numeric(5, 2), nullable=False)
    semester = Column(String(20))
    exam_date = Column(Date)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    
    student = relationship("Student", back_populates="marks")
    subject = relationship("Subject", back_populates="marks")
    teacher = relationship("Teacher", back_populates="marks")

class Attendance(Base):
    __tablename__ = 'attendance'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    subject_id = Column(Integer, ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(Enum('present', 'absent', 'late'), nullable=False)
    remarks = Column(Text)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    
    student = relationship("Student", back_populates="attendance_records")
    subject = relationship("Subject", back_populates="attendance_records")

class AIFeedback(Base):
    __tablename__ = 'ai_feedback'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'), nullable=False)
    risk_level = Column(Enum('LOW', 'MEDIUM', 'HIGH'), nullable=False)
    advice = Column(Text, nullable=False)
    student_response = Column(Text)
    response_date = Column(TIMESTAMP)
    attendance_score = Column(Numeric(5, 2))
    marks_score = Column(Numeric(5, 2))
    gpa_score = Column(Numeric(3, 2))
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    
    student = relationship("Student", back_populates="ai_feedbacks")
