const API_BASE_URL = 'http://localhost:5000/api';

let token = localStorage.getItem('token');
let user = JSON.parse(localStorage.getItem('user') || 'null');

// Show/hide forms
function showLogin() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('registerForm').style.display = 'none';
    document.getElementById('message').style.display = 'none';
}

function showRegister() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'block';
    document.getElementById('message').style.display = 'none';
}

// Show message
function showMessage(message, type) {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = message;
    messageDiv.className = `message ${type}`;
    messageDiv.style.display = 'block';
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 5000);
}

// Login
document.getElementById('loginFormElement').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            token = data.access_token;
            user = data.user;
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(user));
            
            console.log('=== LOGIN SUCCESS ===');
            console.log('Token stored:', token ? token.substring(0, 50) + '...' : 'NONE');
            console.log('User stored:', JSON.stringify(user));
            console.log('localStorage token:', localStorage.getItem('token') ? 'FOUND' : 'NOT FOUND');
            console.log('localStorage user:', localStorage.getItem('user') ? 'FOUND' : 'NOT FOUND');
            console.log('=====================');
            
            showMessage('Login successful!', 'success');
            redirectBasedOnRole(user.role);
        } else {
            showMessage(data.error || 'Login failed', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
    }
});

// Register
document.getElementById('registerFormElement').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const name = document.getElementById('registerName').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    const role = document.getElementById('registerRole').value;
    const customId = document.getElementById('registerCustomId').value;
    const registrationNumber = document.getElementById('registerRegistrationNumber').value;
    const dateOfBirth = document.getElementById('registerDateOfBirth').value;
    const department = document.getElementById('registerDepartment').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, email, password, role, customId, registrationNumber, dateOfBirth, department })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage('Registration successful! Please login.', 'success');
            showLogin();
        } else {
            showMessage(data.error || 'Registration failed', 'error');
        }
    } catch (error) {
        showMessage('Network error. Please try again.', 'error');
    }
});

// Toggle custom ID field based on role selection
function toggleCustomIdField() {
    const role = document.getElementById('registerRole').value;
    const customIdGroup = document.getElementById('customIdGroup');
    const customIdInput = document.getElementById('registerCustomId');
    const registrationNumberGroup = document.getElementById('registrationNumberGroup');
    const dateOfBirthGroup = document.getElementById('dateOfBirthGroup');
    const departmentGroup = document.getElementById('departmentGroup');
    
    if (role === 'student') {
        customIdGroup.style.display = 'block';
        registrationNumberGroup.style.display = 'block';
        dateOfBirthGroup.style.display = 'block';
        departmentGroup.style.display = 'none';
        customIdInput.placeholder = 'Enter your student ID (e.g., S2024-001)';
    } else if (role === 'teacher') {
        customIdGroup.style.display = 'block';
        registrationNumberGroup.style.display = 'block';
        dateOfBirthGroup.style.display = 'none';
        departmentGroup.style.display = 'block';
        customIdInput.placeholder = 'Enter your teacher ID (e.g., T2024-001)';
    } else {
        customIdGroup.style.display = 'none';
        registrationNumberGroup.style.display = 'none';
        dateOfBirthGroup.style.display = 'none';
        departmentGroup.style.display = 'none';
        customIdInput.value = '';
    }
}

document.getElementById('registerRole').addEventListener('change', toggleCustomIdField);

// Redirect based on role
function redirectBasedOnRole(role) {
    switch(role) {
        case 'student':
            window.location.href = 'student-dashboard.html';
            break;
        case 'teacher':
            window.location.href = 'teacher-dashboard.html';
            break;
        case 'admin':
            window.location.href = 'admin-dashboard.html';
            break;
        default:
            window.location.href = 'index.html';
    }
}

// Check if already logged in
if (token && user) {
    redirectBasedOnRole(user.role);
}
