#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test login system"""

import requests

# Test 1: Access / without login (should redirect)
print('Test 1: Access / without login')
r = requests.get('http://localhost:5000/', allow_redirects=False)
print(f'  Status: {r.status_code}')
if r.status_code in [301, 302, 303, 307]:
    print(f'  Redirects to: {r.headers.get("Location", "N/A")}')

# Test 2: Access /login
print('\nTest 2: Access /login')
r = requests.get('http://localhost:5000/login')
print(f'  Status: {r.status_code}')
print(f'  Contains "DentalCare": {"DentalCare" in r.text}')
print(f'  Contains "form": {"form" in r.text}')
print(f'  Contains "username": {"username" in r.text}')
print(f'  Contains "password": {"password" in r.text}')

# Test 3: Try to access /dashboard without login
print('\nTest 3: Access /dashboard without login')
r = requests.get('http://localhost:5000/dashboard', allow_redirects=False)
print(f'  Status: {r.status_code}')
if r.status_code in [301, 302, 303, 307]:
    print(f'  Redirects to: {r.headers.get("Location", "N/A")}')

# Test 4: Login with correct credentials
print('\nTest 4: Login with correct credentials')
session = requests.Session()
r = session.post('http://localhost:5000/login', data={
    'username': 'admin',
    'password': 'admin123'
}, allow_redirects=False)
print(f'  Status: {r.status_code}')
if r.status_code in [301, 302, 303, 307]:
    print(f'  Redirects to: {r.headers.get("Location", "N/A")}')
print(f'  Session cookies: {len(session.cookies)}')

# Test 5: Access /dashboard with logged-in session
print('\nTest 5: Access /dashboard with logged-in session')
r = session.get('http://localhost:5000/dashboard')
print(f'  Status: {r.status_code}')
print(f'  Contains "DentalCare Pro": {"DentalCare Pro" in r.text}')
print(f'  Contains dashboard content: {"Hệ Thống" in r.text or "home.html" in r.text}')

# Test 6: Try API /predict without login (new session)
print('\nTest 6: Try /api/predict without login')
r = requests.get('http://localhost:5000/api/predict')
print(f'  Status: {r.status_code}')
if r.status_code == 401:
    print(f'  Response: {r.json()}')

# Test 7: Try API /predict with login
print('\nTest 7: Try /api/predict with login session')
r = session.get('http://localhost:5000/api/predict')
print(f'  Status: {r.status_code}')

# Test 8: Login with wrong credentials
print('\nTest 8: Login with wrong credentials')
session2 = requests.Session()
r = session2.post('http://localhost:5000/login', data={
    'username': 'admin',
    'password': 'wrongpassword'
}, allow_redirects=False)
print(f'  Status: {r.status_code}')
print(f'  Contains "Sai tài khoản": {"Sai tài khoản" in r.text}')
print(f'  No redirect (stays on login): {r.status_code != 302}')

# Test 9: Logout
print('\nTest 9: Logout')
r = session.get('http://localhost:5000/logout', allow_redirects=False)
print(f'  Status: {r.status_code}')
if r.status_code in [301, 302, 303, 307]:
    print(f'  Redirects to: {r.headers.get("Location", "N/A")}')

# Test 10: Try to access /dashboard after logout
print('\nTest 10: Access /dashboard after logout')
r = session.get('http://localhost:5000/dashboard', allow_redirects=False)
print(f'  Status: {r.status_code}')
if r.status_code in [301, 302, 303, 307]:
    print(f'  Redirects to: {r.headers.get("Location", "N/A")}')

print('\n✓ All tests completed!')
