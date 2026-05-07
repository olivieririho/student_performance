# Student Performance Management System with AI Integration

A full-stack web application that helps schools track student academic performance, manage attendance and marks, and provides AI-powered feedback and predictions.

## Features

- **User Roles**: Student, Teacher, Admin with role-based access control
- **Authentication**: JWT-based authentication with password hashing
- **Student Dashboard**: View GPA, attendance, marks, and AI feedback
- **Teacher Dashboard**: Add/update marks, mark attendance, view students
- **Admin Dashboard**: Manage users and subjects, view system reports
- **AI-Powered Risk Prediction**: Rule-based AI that predicts student risk levels (LOW/MEDIUM/HIGH) based on attendance, marks, and GPA

## Tech Stack

### Backend
- Python 3.8+
- Flask (REST API)
- MySQL Database
- JWT Authentication
- SQLAlchemy (ORM)
- bcrypt (Password hashing)

### Frontend
- HTML5/CSS3/JavaScript
- Responsive design
- Fetch API for API calls

### AI Module
- Python
- Rule-based prediction system
- Optional: Scikit-learn for ML-based predictions

## Project Structure

```
student_system/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config/
│   │   └── config.py          # Configuration settings
│   ├── models/
│   │   └── models.py          # SQLAlchemy models
│   ├── routes/
│   │   ├── auth.py            # Authentication routes
│   │   ├── student.py         # Student routes
│   │   ├── teacher.py         # Teacher routes
│   │   ├── admin.py           # Admin routes
│   │   └── ai.py              # AI prediction routes
│   └── services/              # Business logic (if needed)
├── frontend/
│   ├── index.html             # Login/Registration page
│   ├── student-dashboard.html # Student dashboard
│   ├── teacher-dashboard.html # Teacher dashboard
│   ├── admin-dashboard.html   # Admin dashboard
│   ├── styles.css             # Global styles
│   ├── auth.js                # Authentication logic
│   ├── student-dashboard.js   # Student dashboard logic
│   ├── teacher-dashboard.js   # Teacher dashboard logic
│   └── admin-dashboard.js     # Admin dashboard logic
├── ai_model/
│   └── predict.py             # AI prediction module
├── database/
│   └── schema.sql             # MySQL database schema
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Setup Instructions

### Prerequisites

1. Python 3.8 or higher
2. MySQL Server 5.7 or higher
3. pip (Python package manager)

### Step 1: Clone/Download the Project

Navigate to the project directory:
```bash
cd c:\xampp\htdocs\projectines\student
```

### Step 2: Set up MySQL Database

1. Open MySQL command line or MySQL Workbench
2. Execute the schema.sql file to create the database and tables:
```bash
mysql -u root -p < database/schema.sql
```

Or manually execute the SQL commands in `database/schema.sql`

3. Verify the database was created:
```sql
USE student_system;
SHOW TABLES;
```

### Step 3: Install Python Dependencies

Create a virtual environment (recommended):
```bash
python -m venv venv
```

Activate the virtual environment:
- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

Install dependencies:
```bash
pip install -r requirements.txt
```

### Step 4: Configure Database Connection

Edit `backend/config/config.py` and update the database credentials:

```python
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = 'your_password'
DB_NAME = 'student_system'
```

### Step 5: Run the Flask Backend

Navigate to the backend directory:
```bash
cd backend
```

Run the Flask application:
```bash
python app.py
```

The API will be available at: `http://localhost:5000`

### Step 6: Access the Frontend

Open a web browser and navigate to:
```
file:///c:/xampp/htdocs/projectines/student/frontend/index.html
```

Or use a local server (recommended):
```bash
cd frontend
python -m http.server 8000
```

Then access at: `http://localhost:8000`

## Default Users

The database schema includes sample users:

**Admin:**
- Email: admin@school.edu
- Password: (You'll need to hash a password and update in database)

**Teachers:**
- Email: john.smith@school.edu
- Email: jane.doe@school.edu

**Students:**
- Email: alice.johnson@student.edu
- Email: bob.wilson@student.edu
- Email: charlie.brown@student.edu

**Note**: The passwords in the sample data are placeholder hashes. You should register new users through the registration page or update the passwords in the database.

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info

### Student
- `GET /api/students/{id}/dashboard` - Get student dashboard
- `GET /api/students/{id}/performance` - Get student marks
- `GET /api/students/{id}/attendance` - Get student attendance
- `GET /api/students/{id}/feedback` - Get AI feedback

### Teacher
- `POST /api/teachers/marks` - Add/update student marks
- `POST /api/teachers/attendance` - Mark attendance
- `POST /api/teachers/attendance/batch` - Batch mark attendance
- `GET /api/teachers/students` - Get all students
- `GET /api/teachers/dashboard` - Get teacher dashboard

### Admin
- `GET /api/admin/users` - Get all users
- `POST /api/admin/users` - Create new user
- `PUT /api/admin/users/{id}` - Update user
- `DELETE /api/admin/users/{id}` - Delete user
- `GET /api/admin/subjects` - Get all subjects
- `POST /api/admin/subjects` - Create new subject
- `PUT /api/admin/subjects/{id}` - Update subject
- `DELETE /api/admin/subjects/{id}` - Delete subject
- `GET /api/admin/dashboard` - Get admin dashboard stats

### AI
- `POST /api/ai/predict` - Predict risk from input data
- `POST /api/ai/student/{id}/predict` - Predict risk from database data
- `GET /api/ai/student/{id}/feedback` - Get AI feedback history

## AI Risk Prediction Logic

The system uses a rule-based AI to predict student risk levels:

**Risk Score Calculation:**
- Attendance < 50%: +30 risk points
- Attendance 50-75%: +15 risk points
- Marks < 50%: +40 risk points
- Marks 50-70%: +20 risk points
- GPA < 2.0: +20 risk points
- GPA 2.0-2.7: +10 risk points

**Risk Levels:**
- **HIGH**: Risk score >= 50
- **MEDIUM**: Risk score 25-49
- **LOW**: Risk score < 25

The AI provides personalized advice based on the student's performance metrics.

## Development

### Adding New Features

1. **Backend**: Add new routes in the appropriate route file in `backend/routes/`
2. **Frontend**: Add new HTML pages and JavaScript files in `frontend/`
3. **Database**: Update the schema in `database/schema.sql` and models in `backend/models/models.py`
4. **AI**: Enhance prediction logic in `ai_model/predict.py`

### Testing

Test the API endpoints using:
- Postman
- curl
- Browser DevTools Network tab

## Security Considerations

- Change the SECRET_KEY in `backend/config/config.py` for production
- Use environment variables for sensitive credentials
- Implement rate limiting for API endpoints
- Add HTTPS in production
- Regularly update dependencies
- Implement proper input validation

## Troubleshooting

**Database Connection Error:**
- Verify MySQL is running
- Check database credentials in config.py
- Ensure the database exists

**CORS Error:**
- Flask-CORS is enabled in app.py
- Ensure the frontend is served from a local server

**JWT Token Expiration:**
- Tokens expire after 24 hours (configurable in config.py)
- Users need to log in again after expiration

## Future Enhancements

- [ ] Machine Learning model for risk prediction
- [ ] Email notifications for attendance alerts
- [ ] PDF report generation
- [ ] Mobile app
- [ ] Real-time notifications
- [ ] Data visualization charts
- [ ] Export data to Excel/CSV
- [ ] Parent portal
- [ ] Assignment submission system
- [ ] Online exam system

## License

This project is for educational purposes.

## Support

For issues or questions, please refer to the API documentation or contact the development team.
