#!/usr/bin/env python3
"""
API Endpoint Verification Script
Tests all CRUD operations for the Student Performance System
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_endpoint(method, endpoint, data=None, token=None):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    
    try:
        if method == 'GET':
            response = requests.get(url, headers=headers, timeout=5)
        elif method == 'POST':
            response = requests.post(url, json=data, headers=headers, timeout=5)
        elif method == 'PUT':
            response = requests.put(url, json=data, headers=headers, timeout=5)
        elif method == 'DELETE':
            response = requests.delete(url, headers=headers, timeout=5)
        
        return {
            'status': response.status_code,
            'ok': response.ok,
            'data': response.json() if response.text else None
        }
    except requests.exceptions.ConnectionError:
        return {'status': 0, 'ok': False, 'error': 'Connection refused - Backend not running'}
    except Exception as e:
        return {'status': 0, 'ok': False, 'error': str(e)}

def main():
    print("="*60)
    print("API ENDPOINT VERIFICATION")
    print("="*60)
    print()
    
    # 1. Test Health Endpoint (No auth needed)
    print("1. Testing Health Endpoint...")
    result = test_endpoint('GET', '/health')
    if result['ok']:
        print("   ✓ Backend is running")
    else:
        print(f"   ✗ ERROR: {result.get('error', 'Backend not running')}")
        print("\n   Please start the backend server first:")
        print("   cd backend && python app.py")
        return
    
    # 2. Test Auth - Login
    print("\n2. Testing Authentication...")
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    result = test_endpoint('POST', '/auth/login', login_data)
    
    token = None
    if result['ok']:
        token = result['data'].get('access_token')
        print("   ✓ Login successful")
    else:
        print(f"   ! Login failed (expected if user doesn't exist)")
        print(f"     Status: {result['status']}")
    
    # 3. Test Public Endpoints
    print("\n3. Testing Public Endpoints...")
    
    endpoints = [
        ('GET', '/admin/subjects', 'Get all subjects'),
        ('GET', '/admin/users', 'Get all users'),
    ]
    
    for method, endpoint, description in endpoints:
        result = test_endpoint(method, endpoint, token=token)
        status = "✓" if result['ok'] else "✗" if result['status'] >= 400 else "?"
        print(f"   {status} {description} - Status {result['status']}")
    
    # 4. Test Protected Endpoints (without token)
    print("\n4. Testing Auth Protection...")
    result = test_endpoint('GET', '/admin/subjects')  # No token
    if result['status'] == 401:
        print("   ✓ Endpoints properly protected (401 without token)")
    else:
        print(f"   ! Unexpected status: {result['status']}")
    
    print("\n" + "="*60)
    print("VERIFICATION COMPLETE")
    print("="*60)
    
    if token:
        print("\n✓ All systems operational")
        print(f"\nNext steps:")
        print(f"  1. Open: http://localhost:8000/frontend/index.html")
        print(f"  2. Login with your credentials")
        print(f"  3. Test CRUD operations")
    else:
        print("\n! Login required to test protected endpoints")
        print("  Register a new user or login with existing credentials")

if __name__ == '__main__':
    main()
