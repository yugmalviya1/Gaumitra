#!/usr/bin/env python3
"""Test Flask web endpoints for registration and login"""

import requests
import json
from pymongo import MongoClient
from datetime import datetime

def test_web_endpoints():
    print("="*70)
    print("TESTING GAUMITRA WEB ENDPOINTS")
    print("="*70)
    
    base_url = "http://localhost:5000"
    
    # Connect to database for monitoring
    try:
        client = MongoClient('mongodb://localhost:27017/')
        db = client['gaumitra_db']
        users_collection = db['user']
        print("✅ Connected to MongoDB for monitoring")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return
    
    # Test 1: Check if backend is running
    print("\n1. Testing Backend Connection...")
    try:
        response = requests.get(base_url, timeout=5)
        print(f"✅ Backend responding (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Backend not responding: {e}")
        print("Please make sure Flask backend is running on port 5000")
        return
    
    # Get initial user count
    initial_count = users_collection.count_documents({})
    print(f"📊 Initial user count: {initial_count}")
    
    # Test 2: Test registration endpoint
    print("\n2. Testing User Registration...")
    
    # First, clean up any existing test user
    users_collection.delete_one({'username': 'webtest_user'})
    
    registration_data = {
        'username': 'webtest_user',
        'password': 'webtest123',
        'email': 'webtest@example.com',
        'full_name': 'Web Test User'
    }
    
    try:
        print("   Sending registration request...")
        response = requests.post(
            f"{base_url}/register",
            data=registration_data,
            allow_redirects=False,
            timeout=10
        )
        
        print(f"   Response status: {response.status_code}")
        print(f"   Response headers: {dict(response.headers)}")
        
        if response.status_code in [200, 302]:  # 302 is redirect after successful registration
            print("✅ Registration request processed")
            
            # Check if user was actually created in database
            import time
            time.sleep(1)  # Give database time to update
            
            new_user = users_collection.find_one({'username': 'webtest_user'})
            if new_user:
                print("✅ User successfully created in database!")
                print(f"   Username: {new_user['username']}")
                print(f"   Full Name: {new_user.get('full_name', 'N/A')}")
                print(f"   Email: {new_user.get('email', 'N/A')}")
                print(f"   Created: {new_user.get('created_at', 'N/A')}")
                print(f"   Password Hash: {'Present' if new_user.get('password_hash') else 'Missing'}")
            else:
                print("❌ User NOT created in database despite successful response")
                
        else:
            print(f"❌ Registration failed with status {response.status_code}")
            print(f"   Response text: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Registration test failed: {e}")
    
    # Test 3: Test login endpoint
    print("\n3. Testing User Login...")
    
    login_data = {
        'username': 'webtest_user',
        'password': 'webtest123'
    }
    
    try:
        print("   Sending login request...")
        
        # Use session to maintain cookies
        session = requests.Session()
        response = session.post(
            f"{base_url}/login",
            data=login_data,
            allow_redirects=False,
            timeout=10
        )
        
        print(f"   Response status: {response.status_code}")
        print(f"   Response headers: {dict(response.headers)}")
        
        if response.status_code in [200, 302]:  # 302 is redirect after successful login
            print("✅ Login request processed")
            
            # Check if we got session cookies
            if session.cookies:
                print("✅ Session cookies received:")
                for cookie in session.cookies:
                    print(f"   - {cookie.name}: {cookie.value[:20]}...")
            else:
                print("⚠️  No session cookies received")
                
        else:
            print(f"❌ Login failed with status {response.status_code}")
            print(f"   Response text: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Login test failed: {e}")
    
    # Test 4: Test with existing testuser
    print("\n4. Testing Login with Previously Created User...")
    
    existing_login_data = {
        'username': 'testuser',
        'password': 'password123'
    }
    
    try:
        print("   Sending login request for testuser...")
        
        session = requests.Session()
        response = session.post(
            f"{base_url}/login",
            data=existing_login_data,
            allow_redirects=False,
            timeout=10
        )
        
        print(f"   Response status: {response.status_code}")
        
        if response.status_code in [200, 302]:
            print("✅ Login with testuser successful")
        else:
            print(f"❌ Login with testuser failed: {response.status_code}")
            print(f"   Response text: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Testuser login test failed: {e}")
    
    # Test 5: Check final user count
    print("\n5. Final Database Check...")
    final_count = users_collection.count_documents({})
    print(f"📊 Final user count: {final_count}")
    
    if final_count > initial_count:
        print("✅ New users were added through web registration")
    else:
        print("⚠️  No new users added - web registration may not be working")
    
    # Show all users
    print("\n👥 All users in database:")
    users = users_collection.find({}, {'username': 1, 'full_name': 1, 'email': 1, 'created_at': 1})
    for i, user in enumerate(users, 1):
        print(f"   {i}. {user.get('username')} - {user.get('full_name', 'N/A')} ({user.get('created_at', 'N/A')})")
    
    # Cleanup
    print("\n6. Cleanup...")
    users_collection.delete_one({'username': 'webtest_user'})
    print("✅ Test user cleaned up")
    
    print("\n" + "="*70)
    print("WEB ENDPOINT TESTING COMPLETED")
    print("="*70)

if __name__ == "__main__":
    test_web_endpoints()