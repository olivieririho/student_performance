const API_BASE_URL = 'http://localhost:5000/api';

// Check authentication - get fresh token from localStorage
const currentToken = localStorage.getItem('token');
const currentUser = JSON.parse(localStorage.getItem('user') || 'null');

if (!currentToken || !currentUser || currentUser.role !== 'student') {
    alert('Please login as student to access this page');
    window.location.href = 'index.html';
}

// Get student ID - use numeric ID for API calls
const studentId = currentUser.id;

// Display student name in sidebar
if (currentUser) {
    document.getElementById('studentNameSidebar').textContent = currentUser.name || 'Student';
    document.getElementById('studentWelcomeName').textContent = currentUser.name || 'Student';
    document.getElementById('studentIdDisplay').textContent = currentUser.role_specific_id || 'N/A';
    document.getElementById('profileName').textContent = currentUser.name || 'Student';
    document.getElementById('profileStudentId').textContent = `Student ID: ${currentUser.role_specific_id || 'N/A'}`;
    document.getElementById('profileEmail').textContent = `Email: ${currentUser.email || 'N/A'}`;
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
    document.getElementById('feedbackSection').style.display = 'none';
    document.getElementById('profileSection').style.display = 'none';
    
    // Update sidebar navigation
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    event.target.closest('.nav-item').classList.add('active');
    
    // Show selected section
    document.getElementById(`${section}Section`).style.display = 'block';
    
    // Update page title
    const titles = {
        'dashboard': 'Dashboard',
        'marks': 'My Marks',
        'attendance': 'Attendance',
        'feedback': 'AI Feedback',
        'profile': 'My Profile'
    };
    document.getElementById('pageTitle').textContent = titles[section] || 'Dashboard';
    
    // Close sidebar on mobile after selection
    if (window.innerWidth <= 768) {
        toggleSidebar();
    }
    
    event.preventDefault();
}

// Refresh dashboard
function refreshDashboard() {
    loadDashboard();
}

// Refresh marks
function refreshMarks() {
    loadMarks();
}

// Refresh attendance
function refreshAttendance() {
    loadAttendance();
}

// Refresh feedback
function refreshFeedback() {
    loadFeedback();
}

// Load dashboard data
async function loadDashboard() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            window.location.href = 'index.html';
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/student/${studentId}/dashboard`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('gpaValue').textContent = data.gpa.toFixed(2);
            document.getElementById('attendanceValue').textContent = data.attendance_percentage.toFixed(2) + '%';
            document.getElementById('subjectsValue').textContent = data.total_subjects;
            document.getElementById('examsValue').textContent = data.total_exams;
            
            // Update profile section stats
            document.getElementById('profileGPA').textContent = data.gpa.toFixed(2);
            document.getElementById('profileAttendance').textContent = data.attendance_percentage.toFixed(2) + '%';
            document.getElementById('profileSubjects').textContent = data.total_subjects;
            
            if (data.latest_feedback) {
                const feedbackDiv = document.getElementById('latestFeedback');
                const feedbackContent = document.getElementById('feedbackContent');
                feedbackDiv.style.display = 'block';
                
                const riskClass = data.latest_feedback.risk_level === 'HIGH' ? 'feedback-high' : 
                                 data.latest_feedback.risk_level === 'MEDIUM' ? 'feedback-medium' : 'feedback-low';
                
                feedbackContent.innerHTML = `
                    <div class="${riskClass}">
                        <h4>Risk Level: ${data.latest_feedback.risk_level}</h4>
                        <p>${data.latest_feedback.advice}</p>
                    </div>
                `;
            }
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load marks
async function loadMarks() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/student/${studentId}/performance`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const tbody = document.getElementById('marksTable');
            tbody.innerHTML = '';
            
            data.marks.forEach(mark => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${mark.subject.name} (${mark.subject.code})</td>
                    <td>${mark.exam_type}</td>
                    <td>${mark.marks_obtained}</td>
                    <td>${mark.max_marks}</td>
                    <td>${mark.percentage}%</td>
                    <td>${mark.semester || '-'}</td>
                    <td>${mark.exam_date || '-'}</td>
                `;
                tbody.appendChild(row);
            });
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading marks:', error);
    }
}

// Load attendance
async function loadAttendance() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/student/${studentId}/attendance`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const tbody = document.getElementById('attendanceTable');
            tbody.innerHTML = '';
            
            data.attendance_records.forEach(record => {
                const row = document.createElement('tr');
                const statusColor = record.status === 'present' ? '#3c3' : 
                                   record.status === 'absent' ? '#c33' : '#fa0';
                row.innerHTML = `
                    <td>${record.subject.name} (${record.subject.code})</td>
                    <td>${record.date}</td>
                    <td style="color: ${statusColor}; font-weight: bold;">${record.status.toUpperCase()}</td>
                    <td>${record.remarks || '-'}</td>
                `;
                tbody.appendChild(row);
            });
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading attendance:', error);
    }
}

// Load feedback
async function loadFeedback() {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        console.log('Loading feedback for student ID:', studentId);
        
        const response = await fetch(`${API_BASE_URL}/student/${studentId}/feedback`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        console.log('Feedback response status:', response.status);
        
        const data = await response.json();
        console.log('Feedback data received:', data);
        
        if (response.ok) {
            const feedbackDiv = document.getElementById('feedbackHistory');
            feedbackDiv.innerHTML = '';
            
            if (!data.feedbacks || data.feedbacks.length === 0) {
                feedbackDiv.innerHTML = '<p class="no-data">No AI feedback available yet. Generate your first AI prediction!</p>';
                return;
            }
            
            data.feedbacks.forEach(feedback => {
                const riskClass = feedback.risk_level === 'HIGH' ? 'feedback-high' : 
                                 feedback.risk_level === 'MEDIUM' ? 'feedback-medium' : 'feedback-low';
                
                // Format date
                const feedbackDate = feedback.created_at ? new Date(feedback.created_at).toLocaleDateString() : 'Unknown';
                const responseDate = feedback.response_date ? new Date(feedback.response_date).toLocaleDateString() : null;
                
                const feedbackItem = document.createElement('div');
                feedbackItem.className = `feedback-item ${riskClass}`;
                
                let responseHTML = '';
                if (feedback.student_response) {
                    responseHTML = `
                        <div class="student-response">
                            <h4><i class="fas fa-reply"></i> Your Response (${responseDate}):</h4>
                            <p>${feedback.student_response}</p>
                        </div>
                    `;
                } else {
                    responseHTML = `
                        <div class="response-form">
                            <textarea id="response-${feedback.id}" placeholder="Write your response to this feedback..." rows="3"></textarea>
                            <button onclick="submitResponse(${feedback.id})" class="btn-sm">Submit Response</button>
                        </div>
                    `;
                }
                
                feedbackItem.innerHTML = `
                    <div class="feedback-header">
                        <h3>Risk Level: ${feedback.risk_level}</h3>
                        <span class="feedback-date">${feedbackDate}</span>
                    </div>
                    <div class="feedback-content">
                        <p><strong>Advice:</strong> ${feedback.advice}</p>
                        <div class="feedback-scores">
                            <span><strong>Attendance:</strong> ${feedback.attendance_score ? feedback.attendance_score.toFixed(2) + '%' : 'N/A'}</span>
                            <span><strong>Marks:</strong> ${feedback.marks_score ? feedback.marks_score.toFixed(2) + '%' : 'N/A'}</span>
                            <span><strong>GPA:</strong> ${feedback.gpa_score ? feedback.gpa_score.toFixed(2) : 'N/A'}</span>
                        </div>
                    </div>
                    ${responseHTML}
                `;
                feedbackDiv.appendChild(feedbackItem);
            });
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            logout();
        } else {
            console.error('Error response:', data);
            const feedbackDiv = document.getElementById('feedbackHistory');
            feedbackDiv.innerHTML = `<p class="error">Error loading feedback: ${data.error || 'Unknown error'}</p>`;
        }
    } catch (error) {
        console.error('Error loading feedback:', error);
        const feedbackDiv = document.getElementById('feedbackHistory');
        feedbackDiv.innerHTML = `<p class="error">Network error: ${error.message}</p>`;
    }
}

// Submit response to AI feedback
async function submitResponse(feedbackId) {
    try {
        const token = localStorage.getItem('token');
        if (!token) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const responseText = document.getElementById(`response-${feedbackId}`).value;
        if (!responseText.trim()) {
            alert('Please enter a response');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/student/${studentId}/feedback/${feedbackId}/respond`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ response: responseText })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Response submitted successfully!');
            loadFeedback(); // Reload feedback to show the response
        } else {
            alert(data.error || 'Failed to submit response');
        }
    } catch (error) {
        console.error('Error submitting response:', error);
        alert('Network error. Please try again.');
    }
}

// Load data on page load
loadDashboard();
loadMarks();
loadAttendance();
loadFeedback();
