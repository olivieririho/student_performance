# API Documentation

## Base URL
```
http://localhost:5000/api
```

## Authentication

Most endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_token>
```

## Endpoints

### Authentication

#### Register User
Create a new user account.

**Endpoint:** `POST /auth/register`

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123",
  "role": "student"
}
```

**Role Options:** `student`, `teacher`, `admin`

**Response (201 Created):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "role": "student"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "User with this email already exists"
}
```

---

#### Login
Authenticate a user and receive JWT token.

**Endpoint:** `POST /auth/login`

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "password123"
}
```

**Response (200 OK):**
```json
{
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "role": "student",
    "role_specific_id": "S0001"
  }
}
```

**Error Response (401 Unauthorized):**
```json
{
  "error": "Invalid email or password"
}
```

---

#### Get Current User
Get information about the currently authenticated user.

**Endpoint:** `GET /auth/me`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "role": "student",
    "student_id": "S0001",
    "enrollment_date": "2024-01-15"
  }
}
```

---

### Student Endpoints

#### Get Student Dashboard
Get student overview including GPA, attendance, and latest AI feedback.

**Endpoint:** `GET /students/{student_id}/dashboard`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "student": {
    "id": 1,
    "student_id": "S0001",
    "name": "John Doe",
    "email": "john@example.com"
  },
  "gpa": 3.5,
  "attendance_percentage": 90.0,
  "total_subjects": 5,
  "total_exams": 15,
  "latest_feedback": {
    "risk_level": "LOW",
    "advice": "Excellent performance! Keep up the good work."
  }
}
```

---

#### Get Student Performance
Get all marks and performance data for a student.

**Endpoint:** `GET /students/{student_id}/performance`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "marks": [
    {
      "id": 1,
      "subject": {
        "id": 1,
        "name": "Introduction to Programming",
        "code": "CS101",
        "credits": 3
      },
      "exam_type": "Midterm",
      "marks_obtained": 85.0,
      "max_marks": 100.0,
      "percentage": 85.0,
      "semester": "Fall 2024",
      "exam_date": "2024-10-15"
    }
  ]
}
```

---

#### Get Student Attendance
Get attendance records for a student.

**Endpoint:** `GET /students/{student_id}/attendance`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "attendance_records": [
    {
      "id": 1,
      "subject": {
        "id": 1,
        "name": "Introduction to Programming",
        "code": "CS101"
      },
      "date": "2024-09-01",
      "status": "present",
      "remarks": null
    }
  ],
  "summary": [
    {
      "subject_name": "Introduction to Programming",
      "subject_code": "CS101",
      "present": 28,
      "absent": 2,
      "late": 0,
      "total": 30,
      "percentage": 93.33
    }
  ]
}
```

---

#### Get Student Feedback
Get AI feedback history for a student.

**Endpoint:** `GET /students/{student_id}/feedback`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "feedbacks": [
    {
      "id": 1,
      "risk_level": "LOW",
      "advice": "Excellent performance! Keep up the good work.",
      "attendance_score": 90.0,
      "marks_score": 85.0,
      "gpa_score": 3.5,
      "created_at": "2024-10-20 10:30:00"
    }
  ]
}
```

---

### Teacher Endpoints

#### Add/Update Marks
Add new marks or update existing marks for a student.

**Endpoint:** `POST /teachers/marks`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "student_id": 1,
  "subject_id": 1,
  "exam_type": "Midterm",
  "marks_obtained": 85.0,
  "max_marks": 100.0,
  "semester": "Fall 2024",
  "exam_date": "2024-10-15"
}
```

**Response (201 Created):**
```json
{
  "message": "Marks added successfully"
}
```

**Response (200 OK):**
```json
{
  "message": "Marks updated successfully"
}
```

---

#### Mark Attendance
Mark attendance for a student.

**Endpoint:** `POST /teachers/attendance`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "student_id": 1,
  "subject_id": 1,
  "date": "2024-09-01",
  "status": "present",
  "remarks": "On time"
}
```

**Status Options:** `present`, `absent`, `late`

**Response (201 Created):**
```json
{
  "message": "Attendance marked successfully"
}
```

---

#### Batch Mark Attendance
Mark attendance for multiple students at once.

**Endpoint:** `POST /teachers/attendance/batch`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "attendance_records": [
    {
      "student_id": 1,
      "subject_id": 1,
      "date": "2024-09-01",
      "status": "present"
    },
    {
      "student_id": 2,
      "subject_id": 1,
      "date": "2024-09-01",
      "status": "absent"
    }
  ]
}
```

**Response (201 Created):**
```json
{
  "message": "Batch attendance processed successfully",
  "created": 2,
  "updated": 0
}
```

---

#### Get All Students
Get list of all students.

**Endpoint:** `GET /teachers/students`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "students": [
    {
      "id": 1,
      "student_id": "S0001",
      "name": "John Doe",
      "email": "john@example.com",
      "enrollment_date": "2024-01-15"
    }
  ]
}
```

---

#### Get Teacher Dashboard
Get teacher dashboard statistics.

**Endpoint:** `GET /teachers/dashboard`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "teacher": {
    "id": 1,
    "teacher_id": "T0001",
    "name": "Jane Smith",
    "email": "jane@example.com",
    "department": "Computer Science"
  },
  "stats": {
    "total_students": 50,
    "total_subjects": 5,
    "total_marks_entered": 250
  }
}
```

---

### Admin Endpoints

#### Get All Users
Get list of all users in the system.

**Endpoint:** `GET /admin/users`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "users": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "role": "student",
      "created_at": "2024-01-15 10:00:00"
    }
  ]
}
```

---

#### Get User by ID
Get detailed information about a specific user.

**Endpoint:** `GET /admin/users/{user_id}`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "role": "student",
    "created_at": "2024-01-15 10:00:00",
    "updated_at": "2024-01-15 10:00:00",
    "student_id": "S0001",
    "date_of_birth": "2002-05-15",
    "enrollment_date": "2024-01-15"
  }
}
```

---

#### Create User
Create a new user account.

**Endpoint:** `POST /admin/users`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "name": "Jane Smith",
  "email": "jane@example.com",
  "password": "password123",
  "role": "teacher",
  "department": "Computer Science"
}
```

**Response (201 Created):**
```json
{
  "message": "User created successfully",
  "user_id": 2
}
```

---

#### Update User
Update user information.

**Endpoint:** `PUT /admin/users/{user_id}`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "name": "Jane Smith Updated",
  "email": "jane.updated@example.com"
}
```

**Response (200 OK):**
```json
{
  "message": "User updated successfully"
}
```

---

#### Delete User
Delete a user account.

**Endpoint:** `DELETE /admin/users/{user_id}`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "message": "User deleted successfully"
}
```

---

#### Get All Subjects
Get list of all subjects.

**Endpoint:** `GET /admin/subjects`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "subjects": [
    {
      "id": 1,
      "name": "Introduction to Programming",
      "code": "CS101",
      "credits": 3,
      "description": "Fundamentals of programming"
    }
  ]
}
```

---

#### Create Subject
Create a new subject.

**Endpoint:** `POST /admin/subjects`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "name": "Data Structures",
  "code": "CS201",
  "credits": 4,
  "description": "Algorithms and data structures"
}
```

**Response (201 Created):**
```json
{
  "message": "Subject created successfully",
  "subject_id": 2
}
```

---

#### Update Subject
Update subject information.

**Endpoint:** `PUT /admin/subjects/{subject_id}`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "name": "Data Structures Updated",
  "credits": 5
}
```

**Response (200 OK):**
```json
{
  "message": "Subject updated successfully"
}
```

---

#### Delete Subject
Delete a subject.

**Endpoint:** `DELETE /admin/subjects/{subject_id}`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "message": "Subject deleted successfully"
}
```

---

#### Get Admin Dashboard
Get system-wide statistics.

**Endpoint:** `GET /admin/dashboard`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "stats": {
    "total_users": 55,
    "total_students": 50,
    "total_teachers": 4,
    "total_subjects": 10
  }
}
```

---

### AI Endpoints

#### Predict Risk
Predict student risk level from input data.

**Endpoint:** `POST /ai/predict`

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "attendance": 45,
  "marks": 50,
  "gpa": 2.0
}
```

**Response (200 OK):**
```json
{
  "risk": "HIGH",
  "advice": "Critical: Improve attendance immediately and seek academic support.",
  "risk_score": 90,
  "attendance_score": 45.0,
  "marks_score": 50.0,
  "gpa_score": 2.0
}
```

---

#### Predict Risk for Student
Predict risk level for a specific student using their database data.

**Endpoint:** `POST /ai/student/{student_id}/predict`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "risk": "MEDIUM",
  "advice": "Focus on improving attendance and study regularly.",
  "risk_score": 45,
  "attendance_score": 70.0,
  "marks_score": 65.0,
  "gpa_score": 2.8,
  "feedback_id": 5
}
```

---

#### Get Student AI Feedback
Get AI feedback history for a student.

**Endpoint:** `GET /ai/student/{student_id}/feedback`

**Headers:** `Authorization: Bearer <token>`

**Response (200 OK):**
```json
{
  "feedbacks": [
    {
      "id": 1,
      "risk_level": "LOW",
      "advice": "Excellent performance! Keep up the good work.",
      "attendance_score": 90.0,
      "marks_score": 85.0,
      "gpa_score": 3.5,
      "created_at": "2024-10-20 10:30:00"
    }
  ]
}
```

---

## Error Responses

All endpoints may return the following error responses:

**400 Bad Request:**
```json
{
  "error": "Invalid input data"
}
```

**401 Unauthorized:**
```json
{
  "error": "Authorization token is missing"
}
```

**403 Forbidden:**
```json
{
  "error": "Unauthorized access"
}
```

**404 Not Found:**
```json
{
  "error": "Resource not found"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Internal server error"
}
```

---

## Rate Limiting

Currently, there is no rate limiting implemented. In production, consider adding rate limiting to prevent abuse.

---

## Pagination

Pagination is not currently implemented but can be added for endpoints that return large datasets.

---

## Versioning

Current API version: 1.0.0

Future versions may include versioning in the URL (e.g., `/api/v2/...`).
