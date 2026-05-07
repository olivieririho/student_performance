# Teacher & Student Module API Documentation

## Overview
Complete API reference for Teacher and Student modules in the Student Performance Management System with AI integration.

---

# 🔐 Authentication
All endpoints require JWT authentication via `Authorization: Bearer <token>` header.

---

# 👨‍🏫 TEACHER ENDPOINTS

## Base URL: `/api/teacher`

---

## 1. Marks Management

### 1.1 Add Marks
**POST** `/api/teacher/marks`

Create or update marks for a student.

**Request Body:**
```json
{
  "student_id": 1,
  "subject_id": 1,
  "exam_type": "midterm",
  "marks_obtained": 85,
  "max_marks": 100,
  "semester": "1",
  "exam_date": "2024-01-15"
}
```

**Response (201):**
```json
{
  "message": "Marks added successfully"
}
```

**Rules:**
- Teacher can only add marks for subjects they are assigned to
- Marks cannot be negative or greater than max_marks
- Duplicate records (same student, subject, exam_type, semester) will update existing

---

### 1.2 View Marks List
**GET** `/api/teacher/marks`

View all marks with optional filters.

**Query Parameters:**
- `student_id` (optional) - Filter by student
- `subject_id` (optional) - Filter by subject

**Response (200):**
```json
{
  "marks": [
    {
      "id": 1,
      "student_id": 1,
      "student_name": "John Doe",
      "subject_id": 1,
      "subject_name": "Mathematics",
      "subject_code": "MATH101",
      "exam_type": "midterm",
      "marks_obtained": 85.0,
      "max_marks": 100.0,
      "percentage": 85.0,
      "semester": "1",
      "exam_date": "2024-01-15",
      "teacher_id": 1
    }
  ]
}
```

---

### 1.3 Update Mark
**PUT** `/api/teacher/marks/<mark_id>`

Update a specific mark record.

**Request Body:**
```json
{
  "marks_obtained": 90,
  "max_marks": 100,
  "exam_type": "final",
  "semester": "1",
  "exam_date": "2024-05-20"
}
```

**Response (200):**
```json
{
  "message": "Mark updated successfully"
}
```

---

### 1.4 Delete Mark
**DELETE** `/api/teacher/marks/<mark_id>`

Delete a specific mark record.

**Response (200):**
```json
{
  "message": "Mark deleted successfully"
}
```

---

## 2. Attendance Management

### 2.1 Mark Attendance
**POST** `/api/teacher/attendance`

Mark attendance for a student.

**Request Body:**
```json
{
  "student_id": 1,
  "subject_id": 1,
  "date": "2024-01-15",
  "status": "present",
  "remarks": "On time"
}
```

**Response (201):**
```json
{
  "message": "Attendance marked successfully"
}
```

**Rules:**
- Status must be: `present`, `absent`, or `late`
- One record per student per subject per day
- Duplicate records will update existing

---

### 2.2 Batch Attendance
**POST** `/api/teacher/attendance/batch`

Mark attendance for multiple students at once.

**Request Body:**
```json
{
  "attendance_records": [
    {
      "student_id": 1,
      "subject_id": 1,
      "date": "2024-01-15",
      "status": "present",
      "remarks": "On time"
    },
    {
      "student_id": 2,
      "subject_id": 1,
      "date": "2024-01-15",
      "status": "absent",
      "remarks": "Sick leave"
    }
  ]
}
```

**Response (201):**
```json
{
  "message": "Batch attendance processed successfully",
  "created": 2,
  "updated": 0
}
```

---

### 2.3 View Attendance List
**GET** `/api/teacher/attendance`

View attendance records with optional filters.

**Query Parameters:**
- `student_id` (optional) - Filter by student
- `subject_id` (optional) - Filter by subject
- `date` (optional) - Filter by date (YYYY-MM-DD)

**Response (200):**
```json
{
  "attendance": [
    {
      "id": 1,
      "student_id": 1,
      "student_name": "John Doe",
      "subject_id": 1,
      "subject_name": "Mathematics",
      "subject_code": "MATH101",
      "date": "2024-01-15",
      "status": "present",
      "remarks": "On time"
    }
  ]
}
```

---

### 2.4 Delete Attendance
**DELETE** `/api/teacher/attendance/<attendance_id>`

Delete a specific attendance record.

**Response (200):**
```json
{
  "message": "Attendance deleted successfully"
}
```

---

## 3. Student Management

### 3.1 View All Students
**GET** `/api/teacher/students`

View all students in the system.

**Response (200):**
```json
{
  "students": [
    {
      "id": 1,
      "student_id": "STU001",
      "name": "John Doe",
      "email": "john@example.com",
      "enrollment_date": "2024-01-01"
    }
  ]
}
```

---

### 3.2 View Student Details with Performance
**GET** `/api/teacher/students/<student_id>`

View specific student with complete performance data.

**Response (200):**
```json
{
  "student": {
    "id": 1,
    "student_id": "STU001",
    "name": "John Doe",
    "email": "john@example.com",
    "enrollment_date": "2024-01-01"
  },
  "performance": {
    "gpa": 3.4,
    "marks_percentage": 85.5,
    "attendance_percentage": 92.0,
    "total_exams": 5,
    "total_attendance_records": 25
  },
  "marks_by_subject": {
    "Mathematics": [
      {
        "exam_type": "midterm",
        "marks_obtained": 85.0,
        "max_marks": 100.0,
        "percentage": 85.0
      }
    ]
  },
  "latest_feedback": {
    "risk_level": "LOW",
    "advice": "Continue your excellent performance"
  }
}
```

---

## 4. Teacher Dashboard

### 4.1 Get Dashboard Stats
**GET** `/api/teacher/dashboard`

Get teacher's dashboard statistics.

**Response (200):**
```json
{
  "teacher": {
    "id": 1,
    "teacher_id": "TCH001",
    "name": "Dr. Smith",
    "email": "smith@example.com",
    "department": "Computer Science"
  },
  "stats": {
    "total_students": 50,
    "total_subjects": 5,
    "total_marks_entered": 150
  }
}
```

---

# 🎓 STUDENT ENDPOINTS

## Base URL: `/api/student`

**IMPORTANT:** All student endpoints are **READ-ONLY**. Students cannot modify any data.

---

## 1. Dashboard

### 1.1 Get Student Dashboard
**GET** `/api/student/<student_id>/dashboard`

Get student's dashboard with GPA, attendance, and latest AI feedback.

**Response (200):**
```json
{
  "student": {
    "id": 1,
    "student_id": "STU001",
    "name": "John Doe",
    "email": "john@example.com"
  },
  "gpa": 3.4,
  "attendance_percentage": 92.0,
  "total_subjects": 5,
  "total_exams": 5,
  "latest_feedback": {
    "risk_level": "LOW",
    "advice": "Continue your excellent performance"
  }
}
```

---

## 2. Performance

### 2.1 View Marks
**GET** `/api/student/<student_id>/performance`

View student's marks with subject details.

**Response (200):**
```json
{
  "marks": [
    {
      "id": 1,
      "subject": {
        "id": 1,
        "name": "Mathematics",
        "code": "MATH101",
        "credits": 3
      },
      "exam_type": "midterm",
      "marks_obtained": 85.0,
      "max_marks": 100.0,
      "percentage": 85.0,
      "semester": "1",
      "exam_date": "2024-01-15"
    }
  ]
}
```

---

## 3. Attendance

### 3.1 View Attendance
**GET** `/api/student/<student_id>/attendance`

View student's attendance records with summary by subject.

**Response (200):**
```json
{
  "attendance_records": [
    {
      "id": 1,
      "subject": {
        "id": 1,
        "name": "Mathematics",
        "code": "MATH101"
      },
      "date": "2024-01-15",
      "status": "present",
      "remarks": "On time"
    }
  ],
  "summary": [
    {
      "subject_name": "Mathematics",
      "subject_code": "MATH101",
      "present": 20,
      "absent": 2,
      "late": 1,
      "total": 23,
      "percentage": 86.96
    }
  ]
}
```

---

## 4. AI Feedback

### 4.1 View AI Feedback
**GET** `/api/student/<student_id>/feedback`

View all AI feedback for the student.

**Response (200):**
```json
{
  "feedbacks": [
    {
      "id": 1,
      "risk_level": "LOW",
      "advice": "Continue your excellent performance",
      "attendance_score": 92.0,
      "marks_score": 85.5,
      "gpa_score": 3.4,
      "created_at": "2024-01-15 10:30:00"
    }
  ]
}
```

---

# 🧠 AI ENDPOINTS

## Base URL: `/api/ai`

---

## 1. Risk Prediction

### 1.1 Predict Risk (Manual Input)
**POST** `/api/ai/predict`

Predict risk level using manual input values.

**Request Body:**
```json
{
  "attendance": 75,
  "marks": 60,
  "gpa": 2.0
}
```

**Response (200):**
```json
{
  "risk": "MEDIUM",
  "advice": "Improve your attendance and study regularly",
  "risk_score": 0.5,
  "attendance_score": 75.0,
  "marks_score": 60.0,
  "gpa_score": 2.0
}
```

**Risk Levels:**
- **LOW** (0.0 - 0.33): Good performance
- **MEDIUM** (0.34 - 0.66): Needs improvement
- **HIGH** (0.67 - 1.0): Critical - needs intervention

---

### 1.2 Predict Student Risk (Automatic)
**POST** `/api/ai/student/<student_id>/predict`

Predict risk for a specific student using their actual data from database.

**Response (200):**
```json
{
  "risk": "LOW",
  "advice": "Continue your excellent performance",
  "risk_score": 0.2,
  "attendance_score": 92.0,
  "marks_score": 85.5,
  "gpa_score": 3.4,
  "feedback_id": 1
}
```

**Note:** This endpoint automatically saves the feedback to the database.

---

### 1.3 Get Student Feedback
**GET** `/api/ai/student/<student_id>/feedback`

Get all AI feedback history for a student.

**Response (200):**
```json
{
  "feedbacks": [
    {
      "id": 1,
      "risk_level": "LOW",
      "advice": "Continue your excellent performance",
      "attendance_score": 92.0,
      "marks_score": 85.5,
      "gpa_score": 3.4,
      "created_at": "2024-01-15 10:30:00"
    }
  ]
}
```

---

# 🔐 ACCESS CONTROL

## Role Permissions

| Action | Teacher | Student |
|--------|---------|---------|
| Add marks | ✔️ | ❌ |
| Update marks | ✔️ | ❌ |
| Delete marks | ✔️ | ❌ |
| View marks | ✔️ | ✔️ (own only) |
| Mark attendance | ✔️ | ❌ |
| Update attendance | ✔️ | ❌ |
| Delete attendance | ✔️ | ❌ |
| View attendance | ✔️ | ✔️ (own only) |
| View AI feedback | ✔️ | ✔️ (own only) |
| Trigger AI prediction | ✔️ | ❌ |

## Access Rules

1. **Teacher** can access all student data for their assigned subjects
2. **Student** can only access their own data (read-only)
3. **Admin** has full access to all endpoints
4. All endpoints return 403 Forbidden if role check fails
5. All endpoints return 401 Unauthorized if token is missing or invalid

---

# 📊 DATA VALIDATION RULES

## Marks
- `marks_obtained`: Must be ≥ 0 and ≤ `max_marks`
- `max_marks`: Must be > 0
- `exam_type`: Required string (e.g., "midterm", "final", "quiz")
- `semester`: Optional string

## Attendance
- `status`: Must be one of: "present", "absent", "late"
- `date`: Must be valid date (YYYY-MM-DD)
- One record per student per subject per day

## AI Prediction
- `attendance`: Must be 0-100
- `marks`: Must be 0-100
- `gpa`: Must be 0.0-4.0

---

# 🔄 WORKFLOW EXAMPLES

## Teacher Workflow

1. **Login** → Get JWT token
2. **View Dashboard** → Get statistics
3. **Select Subject** → View assigned students
4. **Add Marks** → POST `/api/teacher/marks`
5. **Mark Attendance** → POST `/api/teacher/attendance`
6. **View Student Performance** → GET `/api/teacher/students/<id>`
7. **Trigger AI Prediction** → POST `/api/ai/student/<id>/predict`
8. **Review AI Feedback** → Check student's risk level
9. **Intervention** (if HIGH risk) → Provide extra support

## Student Workflow

1. **Login** → Get JWT token
2. **View Dashboard** → See GPA, attendance, latest feedback
3. **View Marks** → GET `/api/student/<id>/performance`
4. **View Attendance** → GET `/api/student/<id>/attendance`
5. **View AI Feedback** → GET `/api/student/<id>/feedback`
6. **Take Action** → Follow AI advice to improve

---

# ⚠️ ERROR RESPONSES

All endpoints return errors in this format:

```json
{
  "error": "Error message description"
}
```

**Common HTTP Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request (validation error)
- `401` - Unauthorized (missing/invalid token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `500` - Internal Server Error
