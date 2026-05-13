const API_BASE_URL = 'http://localhost:5000/api';

let token = localStorage.getItem('token');
let user = JSON.parse(localStorage.getItem('user') || 'null');
let allUsers = [];
let allSubjects = [];
let allTeachers = [];

// Check authentication - get fresh token from localStorage
const currentToken = localStorage.getItem('token');
const currentUserStr = localStorage.getItem('user');
const currentUser = currentUserStr ? JSON.parse(currentUserStr) : null;

console.log('=== AUTH DEBUG ===');
console.log('Token exists:', !!currentToken);
console.log('Token value:', currentToken ? currentToken.substring(0, 50) + '...' : 'NONE');
console.log('User string:', currentUserStr);
console.log('User parsed:', currentUser);
console.log('User role:', currentUser ? currentUser.role : 'N/A');
console.log('===================');

if (!currentToken || !currentUser || currentUser.role !== 'admin') {
    console.error('Auth failed - redirecting to login');
    alert('Session expired. Please login again.\n\nDebug: Token=' + !!currentToken + ', User=' + !!currentUser + ', Role=' + (currentUser ? currentUser.role : 'none'));
    window.location.href = 'index.html';
}

// Display admin name
if (currentUser) {
    document.getElementById('adminNameSidebar').textContent = currentUser.name;
}

// Logout function
function logout() {
    localStorage.clear();
    window.location.href = 'index.html';
}

// Debug function to check token status
function checkTokenStatus() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    console.log('=== TOKEN DEBUG ===');
    console.log('Token exists:', !!token);
    console.log('Token length:', token ? token.length : 0);
    console.log('User data:', user);
    
    if (!token) {
        alert('No token found! Please login again.');
        window.location.href = 'index.html';
    } else {
        alert('Token found. Length: ' + token.length + '. Check console for details.');
    }
}

// Clear session and force relogin
function clearSessionAndRelogin() {
    if (confirm('This will clear your session and require you to login again. Continue?')) {
        localStorage.clear();
        sessionStorage.clear();
        window.location.href = 'index.html';
    }
}

// Test if token is valid
async function testTokenValidity() {
    const token = localStorage.getItem('token');
    if (!token) {
        alert('No token found in localStorage');
        return;
    }
    
    console.log('Testing token:', token.substring(0, 50) + '...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/test-token`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        console.log('Token test result:', data);
        
        if (response.ok) {
            alert('Token is VALID! User ID: ' + data.user_id);
        } else {
            alert('Token is INVALID: ' + (data.error || data.detail || 'Unknown error'));
        }
    } catch (error) {
        alert('Error testing token: ' + error.message);
    }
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
    document.getElementById('usersSection').style.display = 'none';
    document.getElementById('subjectsSection').style.display = 'none';
    document.getElementById('teachersSection').style.display = 'none';
    document.getElementById('reportsSection').style.display = 'none';
    document.getElementById('settingsSection').style.display = 'none';
    
    // Update sidebar navigation
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    event.target.closest('.nav-item').classList.add('active');
    
    // Show selected section
    document.getElementById(`${section}Section`).style.display = 'block';
    
    // Update page title
    const titles = {
        'dashboard': 'Dashboard',
        'users': 'Manage Users',
        'subjects': 'Manage Subjects',
        'teachers': 'Manage Teachers',
        'reports': 'Reports',
        'settings': 'Settings'
    };
    document.getElementById('pageTitle').textContent = titles[section] || 'Dashboard';
    
    // Close sidebar on mobile after selection
    if (window.innerWidth <= 768) {
        toggleSidebar();
    }
    
    event.preventDefault();
}

// Show/hide forms
function showAddUserForm() {
    document.getElementById('addUserForm').style.display = 'block';
}

function hideAddUserForm() {
    document.getElementById('addUserForm').style.display = 'none';
    document.getElementById('addUserFormElement').reset();
    document.getElementById('studentFields').style.display = 'none';
    document.getElementById('teacherFields').style.display = 'none';
}

function showAddSubjectForm() {
    document.getElementById('addSubjectForm').style.display = 'block';
}

function hideAddSubjectForm() {
    document.getElementById('addSubjectForm').style.display = 'none';
    document.getElementById('addSubjectFormElement').reset();
}

function showAddTeacherForm() {
    document.getElementById('addTeacherForm').style.display = 'block';
}

function hideAddTeacherForm() {
    document.getElementById('addTeacherForm').style.display = 'none';
    document.getElementById('addTeacherFormElement').reset();
}

// Toggle role-specific fields
function toggleRoleFields() {
    const role = document.getElementById('newUserRole').value;
    document.getElementById('studentFields').style.display = role === 'student' ? 'block' : 'none';
    document.getElementById('teacherFields').style.display = role === 'teacher' ? 'block' : 'none';
}

// Refresh dashboard
function refreshDashboard() {
    loadDashboardStats();
    loadUsers();
    loadSubjects();
    loadRecentActivity();
    loadSystemAlerts();
}

// Load dashboard stats
async function loadDashboardStats() {
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            console.error('No token found');
            return;
        }
        
        console.log('=== API CALL DEBUG ===');
        console.log('URL:', `${API_BASE_URL}/admin/dashboard`);
        console.log('Token being sent:', currentToken.substring(0, 50) + '...');
        console.log('Authorization header:', `Bearer ${currentToken.substring(0, 30)}...`);
        
        const response = await fetch(`${API_BASE_URL}/admin/dashboard`, {
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        console.log('Response status:', response.status);
        console.log('Response OK:', response.ok);
        
        const data = await response.json();
        console.log('Response data:', data);
        
        if (response.ok) {
            document.getElementById('totalUsers').textContent = data.stats.total_users;
            document.getElementById('totalStudents').textContent = data.stats.total_students;
            document.getElementById('totalTeachers').textContent = data.stats.total_teachers;
            document.getElementById('totalSubjects').textContent = data.stats.total_subjects;
        } else if (response.status === 401) {
            console.error('401 Error details:', data);
            alert('Session expired: ' + (data.error || data.detail || 'Token invalid'));
            logout();
        }
    } catch (error) {
        console.error('Network error:', error);
    }
}

// Load recent activity
function loadRecentActivity() {
    const activityDiv = document.getElementById('recentActivity');
    const activities = [
        { text: 'New user registered: Alice Johnson', time: '2 minutes ago' },
        { text: 'Subject "Data Structures" updated', time: '15 minutes ago' },
        { text: 'System backup completed', time: '1 hour ago' }
    ];
    
    activityDiv.innerHTML = activities.map(a => `
        <div class="activity-item">
            <p>${a.text}</p>
            <small style="color: #666;">${a.time}</small>
        </div>
    `).join('');
}

// Load system alerts
function loadSystemAlerts() {
    const alertsDiv = document.getElementById('systemAlerts');
    const alerts = [
        { text: 'Database backup scheduled for tonight at 2 AM', type: 'info' },
        { text: '3 users with attendance below 50%', type: 'warning' }
    ];
    
    alertsDiv.innerHTML = alerts.map(a => `
        <div class="alert-item ${a.type}">
            <p>${a.text}</p>
        </div>
    `).join('');
}

// Filter users by search
function filterUsers() {
    const searchTerm = document.getElementById('userSearch').value.toLowerCase();
    const filteredUsers = allUsers.filter(u => 
        u.name.toLowerCase().includes(searchTerm) || 
        u.email.toLowerCase().includes(searchTerm) ||
        u.role.toLowerCase().includes(searchTerm)
    );
    displayUsers(filteredUsers);
}

// Filter users by role
function filterByRole(role, clickedBtn) {
    document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
    
    // Get the clicked button from event if not passed directly
    const btn = clickedBtn || (typeof event !== 'undefined' ? event.target : null);
    if (btn) btn.classList.add('active');
    
    // Ensure we have user data
    if (!allUsers || allUsers.length === 0) {
        console.log('No users loaded yet, loading...');
        loadUsers();
        return;
    }
    
    const filteredUsers = role === 'all' ? allUsers : allUsers.filter(u => u.role === role);
    displayUsers(filteredUsers);
    
    console.log(`Filtered by ${role}:`, filteredUsers.length, 'users');
}

// Display users in table
function displayUsers(users) {
    const tbody = document.getElementById('usersTable');
    tbody.innerHTML = '';
    
    if (!users || users.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 30px; color: #666;">
                    <i class="fas fa-info-circle" style="font-size: 24px; margin-bottom: 10px; display: block;"></i>
                    No users found. Click "+ Add New User" to create one.
                </td>
            </tr>
        `;
        return;
    }
    
    users.forEach(u => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${u.id}</td>
            <td>${u.name}</td>
            <td>${u.email}</td>
            <td><span class="status-badge active">${u.role.toUpperCase()}</span></td>
            <td><span class="status-badge active">Active</span></td>
            <td>${u.created_at.split('T')[0]}</td>
            <td>
                <button onclick="viewUser(${u.id})" style="background: #667eea; width: auto; padding: 5px 10px; margin-right: 5px;"><i class="fas fa-eye"></i></button>
                <button onclick="deleteUser(${u.id})" style="background: #c33; width: auto; padding: 5px 10px;"><i class="fas fa-trash"></i></button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Load users
async function loadUsers() {
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            console.error('No token found');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users`, {
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            allUsers = data.users;
            displayUsers(allUsers);
        } else if (response.status === 401) {
            console.error('Token expired or invalid');
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

// View user details
async function viewUser(userId) {
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users/${userId}`, {
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert(`User Details:\n\nName: ${data.user.name}\nEmail: ${data.user.email}\nRole: ${data.user.role}\nCreated: ${data.user.created_at}`);
        }
    } catch (error) {
        alert('Error loading user details');
    }
}

// Export users to CSV
function exportUsers() {
    const headers = ['ID', 'Name', 'Email', 'Role', 'Created At'];
    const csvContent = [
        headers.join(','),
        ...allUsers.map(u => `${u.id},${u.name},${u.email},${u.role},${u.created_at.split('T')[0]}`)
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'users_export.csv';
    a.click();
}

// Add user
document.getElementById('addUserFormElement').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const data = {
        name: document.getElementById('newUserName').value,
        email: document.getElementById('newUserEmail').value,
        password: document.getElementById('newUserPassword').value,
        role: document.getElementById('newUserRole').value
    };
    
    // Add role-specific fields
    if (data.role === 'student' && document.getElementById('studentDob').value) {
        data.date_of_birth = document.getElementById('studentDob').value;
    }
    if (data.role === 'teacher' && document.getElementById('teacherDept').value) {
        data.department = document.getElementById('teacherDept').value;
    }
    
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${currentToken}`
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('User created successfully!');
            hideAddUserForm();
            loadUsers();
            loadDashboardStats();
        } else {
            alert(result.error || 'Failed to create user');
        }
    } catch (error) {
        alert('Network error. Please try again.');
    }
});

// Delete user
async function deleteUser(userId) {
    if (!confirm('Are you sure you want to delete this user?')) {
        return;
    }
    
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users/${userId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('User deleted successfully!');
            loadUsers();
            loadDashboardStats();
        } else {
            alert(result.error || 'Failed to delete user');
        }
    } catch (error) {
        alert('Network error. Please try again.');
    }
}

// Filter subjects by search
function filterSubjects() {
    const searchTerm = document.getElementById('subjectSearch').value.toLowerCase();
    const filteredSubjects = allSubjects.filter(s => 
        s.name.toLowerCase().includes(searchTerm) || 
        s.code.toLowerCase().includes(searchTerm)
    );
    displaySubjects(filteredSubjects);
}

// Filter teachers by search
function filterTeachers() {
    const searchTerm = document.getElementById('teacherSearch').value.toLowerCase();
    const filteredTeachers = allTeachers.filter(t => 
        t.name.toLowerCase().includes(searchTerm) || 
        t.email.toLowerCase().includes(searchTerm) ||
        t.department.toLowerCase().includes(searchTerm)
    );
    displayTeachers(filteredTeachers);
}

// Display teachers in table
function displayTeachers(teachers) {
    const tbody = document.getElementById('teachersTable');
    tbody.innerHTML = '';
    
    teachers.forEach(t => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${t.id}</td>
            <td>${t.teacher_id || 'N/A'}</td>
            <td>${t.name}</td>
            <td>${t.email}</td>
            <td>${t.department || 'N/A'}</td>
            <td>
                <button onclick="viewTeacher(${t.id})" style="background: #667eea; width: auto; padding: 5px 10px; margin-right: 5px;"><i class="fas fa-eye"></i></button>
                <button onclick="deleteTeacher(${t.id})" style="background: #c33; width: auto; padding: 5px 10px;"><i class="fas fa-trash"></i></button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Load teachers
async function loadTeachers() {
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            console.error('No token found');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users`, {
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            allTeachers = data.users.filter(u => u.role === 'teacher');
            displayTeachers(allTeachers);
        } else if (response.status === 401) {
            console.error('Token expired or invalid');
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading teachers:', error);
    }
}

// View teacher details
async function viewTeacher(teacherId) {
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users/${teacherId}`, {
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert(`Teacher Details:\n\nName: ${data.user.name}\nEmail: ${data.user.email}\nDepartment: ${data.user.department || 'N/A'}\nTeacher ID: ${data.user.teacher_id || 'N/A'}`);
        }
    } catch (error) {
        alert('Error loading teacher details');
    }
}

// Export teachers to CSV
function exportTeachers() {
    const headers = ['ID', 'Teacher ID', 'Name', 'Email', 'Department'];
    const csvContent = [
        headers.join(','),
        ...allTeachers.map(t => `${t.id},${t.teacher_id || 'N/A'},${t.name},${t.email},${t.department || 'N/A'}`)
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'teachers_export.csv';
    a.click();
}

// Add teacher
document.getElementById('addTeacherFormElement').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const data = {
        name: document.getElementById('teacherName').value,
        email: document.getElementById('teacherEmail').value,
        password: document.getElementById('teacherPassword').value,
        role: 'teacher',
        teacher_id: document.getElementById('teacherId').value,
        department: document.getElementById('teacherDepartment').value
    };
    
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${currentToken}`
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('Teacher created successfully!');
            hideAddTeacherForm();
            loadTeachers();
            loadDashboardStats();
        } else {
            alert(result.error || 'Failed to create teacher');
        }
    } catch (error) {
        alert('Network error. Please try again.');
    }
});

// Delete teacher
async function deleteTeacher(teacherId) {
    if (!confirm('Are you sure you want to delete this teacher?')) {
        return;
    }
    
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/users/${teacherId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('Teacher deleted successfully!');
            loadTeachers();
            loadDashboardStats();
        } else {
            alert(result.error || 'Failed to delete teacher');
        }
    } catch (error) {
        alert('Network error. Please try again.');
    }
}

// Display subjects in table
function displaySubjects(subjects) {
    const tbody = document.getElementById('subjectsTable');
    tbody.innerHTML = '';
    
    subjects.forEach(subject => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${subject.id}</td>
            <td>${subject.name}</td>
            <td>${subject.code}</td>
            <td>${subject.credits}</td>
            <td>${subject.description || '-'}</td>
            <td>
                <button onclick="deleteSubject(${subject.id})" style="background: #c33; width: auto; padding: 5px 10px;"><i class="fas fa-trash"></i></button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Load subjects
async function loadSubjects() {
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            console.error('No token found');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/subjects`, {
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            allSubjects = data.subjects;
            displaySubjects(allSubjects);
        } else if (response.status === 401) {
            console.error('Token expired or invalid');
            alert('Session expired. Please login again.');
            logout();
        }
    } catch (error) {
        console.error('Error loading subjects:', error);
    }
}

// Export subjects to CSV
function exportSubjects() {
    const headers = ['ID', 'Name', 'Code', 'Credits', 'Description'];
    const csvContent = [
        headers.join(','),
        ...allSubjects.map(s => `${s.id},${s.name},${s.code},${s.credits},"${s.description || ''}"`)
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'subjects_export.csv';
    a.click();
}

// Add subject
document.getElementById('addSubjectFormElement').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    // Get fresh token from localStorage
    const currentToken = localStorage.getItem('token');
    
    console.log('Token from localStorage:', currentToken ? 'Found' : 'Not found');
    console.log('Token length:', currentToken ? currentToken.length : 0);
    
    if (!currentToken) {
        alert('No token found. Please login again.');
        window.location.href = 'index.html';
        return;
    }
    
    const data = {
        name: document.getElementById('subjectName').value,
        code: document.getElementById('subjectCode').value,
        credits: parseInt(document.getElementById('subjectCredits').value) || 3,
        description: document.getElementById('subjectDescription').value
    };
    
    console.log('Sending data:', data);
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/subjects`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${currentToken}`
            },
            body: JSON.stringify(data)
        });
        
        console.log('Response status:', response.status);
        
        const result = await response.json();
        console.log('Response data:', result);
        
        if (response.ok) {
            alert('Subject created successfully!');
            document.getElementById('addSubjectFormElement').reset();
            hideAddSubjectForm();
            loadSubjects();
            loadDashboardStats();
        } else if (response.status === 401) {
            alert('Invalid token. Please logout and login again.');
            localStorage.clear();
            window.location.href = 'index.html';
        } else if (response.status === 403) {
            alert('Access denied. You must be an admin to add subjects.');
        } else {
            alert(result.error || `Failed to create subject (${response.status})`);
        }
    } catch (error) {
        console.error('Network error:', error);
        alert('Network error. Please check if the server is running on localhost:5000');
    }
});

// Delete subject
async function deleteSubject(subjectId) {
    if (!confirm('Are you sure you want to delete this subject?')) {
        return;
    }
    
    try {
        const currentToken = localStorage.getItem('token');
        if (!currentToken) {
            alert('Session expired. Please login again.');
            window.location.href = 'index.html';
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/admin/subjects/${subjectId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${currentToken}`
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('Subject deleted successfully!');
            loadSubjects();
            loadDashboardStats();
        } else if (response.status === 401) {
            alert('Session expired. Please login again.');
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = 'index.html';
        } else {
            alert(result.error || 'Failed to delete subject');
        }
    } catch (error) {
        alert('Network error. Please try again.');
    }
}

// Report generation functions - Export actual data
function generateUserReport() {
    if (allUsers.length === 0) {
        alert('No user data available. Please refresh the page.');
        return;
    }
    
    // Create CSV content
    let csv = 'ID,Name,Email,Role,Status,Created At\n';
    allUsers.forEach(u => {
        csv += `${u.id},"${u.name}","${u.email}",${u.role},Active,${u.created_at}\n`;
    });
    
    // Download CSV
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `users_report_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
    
    alert('User report downloaded successfully!');
}

function generatePerformanceReport() {
    alert('Performance Report: Feature requires student marks data. Please ensure students have entered marks.');
}

function generateAttendanceReport() {
    alert('Attendance Report: Feature requires attendance records. Please ensure attendance is marked.');
}

function generateAIReport() {
    alert('Generating AI Analysis Report... This feature would generate AI risk prediction analysis summary.');
}

// Settings functions
function showDatabaseSettings() {
    alert('Database Settings panel would open here to configure database connection parameters.');
}

function showSecuritySettings() {
    alert('Security Settings panel would open here to manage security policies and access controls.');
}

function showNotificationSettings() {
    alert('Notification Settings panel would open here to configure system notifications and alerts.');
}

function showAISettings() {
    alert('AI Settings panel would open here to adjust AI prediction thresholds and parameters.');
}

// Load data on page load
loadDashboardStats();
loadUsers();
loadSubjects();
loadTeachers();
loadRecentActivity();
loadSystemAlerts();
