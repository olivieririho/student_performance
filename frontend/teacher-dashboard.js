const API_BASE_URL = 'http://localhost:5000/api';

// Check authentication - get fresh token from localStorage
const currentToken = localStorage.getItem('token');
const currentUser = JSON.parse(localStorage.getItem('user') || 'null');

if (!currentToken || !currentUser || currentUser.role !== 'teacher') {
    alert('Please login as teacher to access this page');
    window.location.href = 'index.html';
}

// Display teacher name in sidebar
if (currentUser) {
    document.getElementById('teacherNameSidebar').textContent = currentUser.name || 'Teacher';
    document.getElementById('teacherWelcomeName').textContent = currentUser.name || 'Teacher';
    document.getElementById('teacherIdDisplay').textContent = currentUser.role_specific_id || 'N/A';
}

// Logout function
function logout() {
    localStorage.clear();
    window.location.href = 'index.html';
}

// Toggle sidebar for mobile
function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    const overlay = document.querySelector('.sidebar-overlay');
    sidebar.classList.toggle('open');
    overlay.classList.toggle('active');
}

// Show section
function showSection(section) {
    // Hide all sections
    document.getElementById('dashboardSection').style.display = 'none';
    document.getElementById('marksSection').style.display = 'none';
    document.getElementById('attendanceSection').style.display = 'none';
    document.getElementById('studentsSection').style.display = 'none';
    document.getElementById('performanceSection').style.display = 'none';
    
    // Update sidebar navigation (only if called from click event)
    if (event && event.target) {
        document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
        const navItem = event.target.closest('.nav-item');
        if (navItem) {
            navItem.classList.add('active');
        }
        event.preventDefault();
    }
    
    // Show selected section
    document.getElementById(`${section}Section`).style.display = 'block';
    
    // Update page title
    const titles = {
        'dashboard': 'Dashboard',
        'marks': 'Add Marks',
        'attendance': 'Mark Attendance',
        'students': 'View Students',
        'performance': 'Student Performance'
    };
    document.getElementById('pageTitle').textContent = titles[section] || 'Dashboard';
    
    // Close sidebar on mobile after selection
    if (event && window.innerWidth <= 768) {
        toggleSidebar();
    }
}

// Refresh dashboard
function refreshDashboard() {
    loadDashboard();
    loadRecentActivity();
    loadTopPerformers();
}

// Show message
function showMessage(elementId, message, type) {
    const messageDiv = document.getElementById(elementId);
    messageDiv.textContent = message;
    messageDiv.className = `message ${type}`;
    messageDiv.style.display = 'block';
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 5000);
}

// Load dashboard
async function loadDashboard() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            window.location.href = 'index.html';
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/teacher/dashboard`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('totalStudents').textContent = data.stats.total_students;
            document.getElementById('totalSubjects').textContent = data.stats.total_subjects;
            document.getElementById('marksEntered').textContent = data.stats.total_marks_entered;
            
            // Update teacher info if available
            if (data.teacher) {
                document.getElementById('teacherDeptDisplay').textContent = data.teacher.department || 'N/A';
            }
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load recent activity
function loadRecentActivity() {
    const activityDiv = document.getElementById('recentActivity');
    const activities = [
        { text: 'Added marks for 5 students in Mathematics', time: '10 minutes ago' },
        { text: 'Marked attendance for Class A', time: '1 hour ago' },
        { text: 'Updated midterm results', time: '2 hours ago' }
    ];
    
    activityDiv.innerHTML = activities.map(a => `
        <div class="activity-item">
            <p>${a.text}</p>
            <small style="color: #666;">${a.time}</small>
        </div>
    `).join('');
}

// Load top performers
function loadTopPerformers() {
    const performersDiv = document.getElementById('topPerformers');
    performersDiv.innerHTML = `
        <div class="performer-item">
            <span class="performer-rank">1</span>
            <span class="performer-name">Alice Johnson</span>
            <span class="performer-score">95%</span>
        </div>
        <div class="performer-item">
            <span class="performer-rank">2</span>
            <span class="performer-name">Bob Wilson</span>
            <span class="performer-score">92%</span>
        </div>
        <div class="performer-item">
            <span class="performer-rank">3</span>
            <span class="performer-name">Charlie Brown</span>
            <span class="performer-score">88%</span>
        </div>
    `;
}

// Show message
function showMessage(elementId, message, type) {
    const messageDiv = document.getElementById(elementId);
    messageDiv.textContent = message;
    messageDiv.className = `message ${type}`;
    messageDiv.style.display = 'block';
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 5000);
}

// Load dashboard
async function loadDashboard() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            window.location.href = 'index.html';
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/teacher/dashboard`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('totalStudents').textContent = data.stats.total_students;
            document.getElementById('totalSubjects').textContent = data.stats.total_subjects;
            document.getElementById('marksEntered').textContent = data.stats.total_marks_entered;
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load students dropdown
async function loadStudentsDropdown() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/teacher/students`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const studentSelect = document.getElementById('studentSelect');
            const attendanceStudent = document.getElementById('attendanceStudent');
            
            data.students.forEach(student => {
                const option1 = document.createElement('option');
                option1.value = student.id;
                option1.textContent = `${student.name} (${student.student_id})`;
                studentSelect.appendChild(option1);
                
                const option2 = document.createElement('option');
                option2.value = student.id;
                option2.textContent = `${student.name} (${student.student_id})`;
                attendanceStudent.appendChild(option2);
            });
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

// Load subjects dropdown
async function loadSubjectsDropdown() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/subjects`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const subjectSelect = document.getElementById('subjectSelect');
            const attendanceSubject = document.getElementById('attendanceSubject');
            
            data.subjects.forEach(subject => {
                const option1 = document.createElement('option');
                option1.value = subject.id;
                option1.textContent = `${subject.name} (${subject.code})`;
                subjectSelect.appendChild(option1);
                
                const option2 = document.createElement('option');
                option2.value = subject.id;
                option2.textContent = `${subject.name} (${subject.code})`;
                attendanceSubject.appendChild(option2);
            });
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading subjects:', error);
    }
}

// Submit marks
document.getElementById('marksForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const token = localStorage.getItem('token');
    if (!token) {
        alert('Session expired. Please login again.');
        return;
    }
    
    const data = {
        student_id: parseInt(document.getElementById('studentSelect').value),
        subject_id: parseInt(document.getElementById('subjectSelect').value),
        exam_type: document.getElementById('examType').value,
        semester: document.getElementById('semester').value,
        marks_obtained: parseFloat(document.getElementById('marksObtained').value),
        max_marks: parseFloat(document.getElementById('maxMarks').value),
        exam_date: document.getElementById('examDate').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/teacher/marks`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('marksMessage', result.message, 'success');
            document.getElementById('marksForm').reset();
            loadDashboard();
        } else {
            showMessage('marksMessage', result.error || 'Failed to submit marks', 'error');
        }
    } catch (error) {
        showMessage('marksMessage', 'Network error. Please try again.', 'error');
    }
});

// Submit attendance
document.getElementById('attendanceForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const token = localStorage.getItem('token');
    if (!token) {
        alert('Session expired. Please login again.');
        return;
    }
    
    const data = {
        student_id: parseInt(document.getElementById('attendanceStudent').value),
        subject_id: parseInt(document.getElementById('attendanceSubject').value),
        date: document.getElementById('attendanceDate').value,
        status: document.getElementById('attendanceStatus').value,
        remarks: document.getElementById('attendanceRemarks').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/teacher/attendance`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('attendanceMessage', result.message, 'success');
            document.getElementById('attendanceForm').reset();
            loadDashboard();
        } else {
            showMessage('attendanceMessage', result.error || 'Failed to submit attendance', 'error');
        }
    } catch (error) {
        showMessage('attendanceMessage', 'Network error. Please try again.', 'error');
    }
});

// Filter students by search
function filterStudents() {
    const searchTerm = document.getElementById('studentSearch').value.toLowerCase();
    const filteredStudents = allStudents.filter(s => 
        s.name.toLowerCase().includes(searchTerm) || 
        s.student_id.toLowerCase().includes(searchTerm) ||
        s.email.toLowerCase().includes(searchTerm)
    );
    displayStudents(filteredStudents);
}

let allStudents = [];

// Display students in table
function displayStudents(students) {
    const tbody = document.getElementById('studentsTable');
    tbody.innerHTML = '';
    
    students.forEach(student => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${student.student_id}</td>
            <td>${student.name}</td>
            <td>${student.email}</td>
            <td>${student.enrollment_date || '-'}</td>
            <td>
                <button onclick="viewStudentDetails(${student.id})" style="background: #667eea; width: auto; padding: 5px 10px; margin-right: 5px;"><i class="fas fa-eye"></i></button>
                <button onclick="viewStudentPerformance(${student.id})" style="background: #11998e; width: auto; padding: 5px 10px;"><i class="fas fa-chart-bar"></i></button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Load students table
async function loadStudentsTable() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/teacher/students`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            allStudents = data.students;
            displayStudents(allStudents);
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

// Refresh students
function refreshStudents() {
    loadStudentsTable();
}

// View student details
function viewStudentDetails(studentId) {
    const student = allStudents.find(s => s.id === studentId);
    if (student) {
        alert(`Student Details:\n\nName: ${student.name}\nStudent ID: ${student.student_id}\nEmail: ${student.email}\nEnrollment Date: ${student.enrollment_date || 'N/A'}`);
    }
}

// View student performance
function viewStudentPerformance(studentId) {
    showSection('performance');
    document.getElementById('performanceStudentSelect').value = studentId;
    loadStudentPerformance();
}

// Load student performance dropdown
async function loadPerformanceDropdown() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/teacher/students`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const select = document.getElementById('performanceStudentSelect');
            select.innerHTML = '<option value="">Select Student</option>';
            
            data.students.forEach(student => {
                const option = document.createElement('option');
                option.value = student.id;
                option.textContent = `${student.name} (${student.student_id})`;
                select.appendChild(option);
            });
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading students for performance:', error);
    }
}

// Load student performance
async function loadStudentPerformance() {
    const studentId = document.getElementById('performanceStudentSelect').value;
    if (!studentId) {
        document.getElementById('studentGPA').textContent = '-';
        document.getElementById('studentAttendance').textContent = '-';
        document.getElementById('studentRisk').textContent = '-';
        return;
    }
    
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        // Load student details with performance data
        const response = await fetch(`${API_BASE_URL}/teacher/students/${studentId}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('studentGPA').textContent = data.performance.gpa || '-';
            document.getElementById('studentAttendance').textContent = data.performance.attendance_percentage ? data.performance.attendance_percentage + '%' : '-';
            
            // Risk level from latest feedback
            if (data.latest_feedback) {
                const risk = data.latest_feedback.risk_level;
                document.getElementById('studentRisk').textContent = risk;
                document.getElementById('studentRisk').className = 'metric-value ' + (risk === 'LOW' ? 'success' : risk === 'MEDIUM' ? 'warning' : 'danger');
            } else {
                document.getElementById('studentRisk').textContent = 'N/A';
            }
            
            // Display marks by subject
            displayMarksBySubject(data.marks_by_subject);
            
            // Display AI feedback
            displayAIFeedback(data.latest_feedback);
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading student performance:', error);
    }
}

// Display marks by subject
function displayMarksBySubject(marksBySubject) {
    const container = document.getElementById('marksHistory');
    if (!marksBySubject || Object.keys(marksBySubject).length === 0) {
        container.innerHTML = '<p class="no-data">No marks available</p>';
        return;
    }
    
    let html = '';
    for (const [subject, marks] of Object.entries(marksBySubject)) {
        html += `<div class="subject-group"><h5>${subject}</h5>`;
        marks.forEach(m => {
            html += `
                <div class="mark-item">
                    <span class="exam">${m.exam_type}</span>
                    <span class="score">${m.marks_obtained}/${m.max_marks}</span>
                    <span class="percentage">${m.percentage}%</span>
                </div>
            `;
        });
        html += '</div>';
    }
    container.innerHTML = html;
}

// Display AI feedback
function displayAIFeedback(feedback) {
    const container = document.getElementById('aiFeedback');
    if (!feedback) {
        container.innerHTML = '<p class="no-data">No AI feedback available. Click "Generate AI Prediction" to analyze.</p>';
        return;
    }
    
    container.innerHTML = `
        <div class="feedback-${feedback.risk_level.toLowerCase()}">
            <h4>Risk Level: ${feedback.risk_level}</h4>
            <p>${feedback.advice}</p>
        </div>
    `;
}

// Generate AI prediction for selected student
async function generateAIPrediction() {
    const studentId = document.getElementById('performanceStudentSelect').value;
    if (!studentId) {
        alert('Please select a student first.');
        return;
    }
    
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/ai/student/${studentId}/predict`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert(`AI Prediction Complete!\n\nRisk Level: ${data.risk}\nAdvice: ${data.advice}`);
            loadStudentPerformance(); // Refresh to show new feedback
        } else {
            alert('Failed to generate AI prediction: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        alert('Network error. Please try again.');
    }
}

// Refresh performance
function refreshPerformance() {
    loadStudentPerformance();
}

// Load data on page load
loadDashboard();
loadStudentsDropdown();
loadSubjectsDropdown();
loadStudentsTable();
loadPerformanceDropdown();
loadRecentActivity();
loadTopPerformers();
