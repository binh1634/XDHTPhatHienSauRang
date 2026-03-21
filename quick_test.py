#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Quick test of login system"""

import requests

# Test login page
print("Testing login system...")
print("-" * 50)

# Test 1: Check login page
r = requests.get('http://localhost:5000/login')
print(f"Login page: {r.status_code}")
if r.status_code == 200:
    print("   - Title: OK" if "DentalCare" in r.text else "   - Title: FAIL")
    print("   - Form: OK" if "form" in r.text else "   - Form: FAIL")
    print("   - Username field: OK" if "username" in r.text else "   - Username: FAIL")

# Test 2: Check redirect from /
r = requests.get('http://localhost:5000/', allow_redirects=False)
print(f"Redirect from /: {r.status_code}")
if r.status_code in [301, 302]:
    location = r.headers.get('Location', '')
    print(f"   -> {location}")

# Test 3: Login with correct credentials
session = requests.Session()
r = session.post('http://localhost:5000/login', data={
    'username': 'admin',
    'password': 'admin123'
}, allow_redirects=False)
print(f"Login POST: {r.status_code}")
if r.status_code in [301, 302]:
    print(f"   -> Redirects to: {r.headers.get('Location', 'N/A')}")

# Test 4: Access dashboard after login
r = session.get('http://localhost:5000/dashboard')
print(f"Dashboard after login: {r.status_code}")
if r.status_code == 200:
    print("   - Page loaded: OK")

print("-" * 50)
print("Tests completed!")
