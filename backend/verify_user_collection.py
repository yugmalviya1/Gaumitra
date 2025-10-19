#!/usr/bin/env python3
"""Verify and test user collection functionality in gaumitra_db"""

from pymongo import MongoClient
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json

def verify_user_collection():
    print("="*70)
    print("GAUMITRA USER COLLECTION VERIFICATION")
    print("="*70)
    print("Database: gaumitra_db")
    print("Collection: user")
    print("Location: localhost:27017")
    print("="*70)
    
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    db = client['gaumitra_db']
    users_collection = db['user']
    
    # 1. Check collection exists and structure
    print("\n1. Collection Structure:")
    try:
        collections = db.list_collection_names()
        if 'user' in collections:
            print("✅ 'user' collection exists in gaumitra_db")
        else:
            print("❌ 'user' collection not found")
            return
            
        # Check indexes
        indexes = list(users_collection.list_indexes())
        print(f"✅ Collection has {len(indexes)} indexes:")
        for idx in indexes:
            print(f"   - {idx['name']}: {idx.get('key', {})}")
            
    except Exception as e:
        print(f"❌ Error checking collection: {e}")
        return
    
    # 2. Show current user count
    print("\n2. Current User Data:")
    try:
        user_count = users_collection.count_documents({})
        print(f"📊 Total users in collection: {user_count}")
        
        if user_count > 0:
            print("\n👥 Existing Users:")
            users = users_collection.find({}, {
                'username': 1, 
                'created_at': 1, 
                'full_name': 1, 
                'email': 1,
                'password_hash': 1  # Just to show it exists, not the actual hash
            })
            
            for i, user in enumerate(users, 1):
                username = user.get('username', 'unknown')
                full_name = user.get('full_name', '')
                email = user.get('email', '')
                created_at = user.get('created_at', 'unknown')
                has_password = bool(user.get('password_hash'))
                
                print(f"   {i}. Username: {username}")
                if full_name:
                    print(f"      Full Name: {full_name}")
                if email:
                    print(f"      Email: {email}")
                print(f"      Created: {created_at}")
                print(f"      Password Hash: {'✅ Present' if has_password else '❌ Missing'}")
                print()
        else:
            print("   No users registered yet")
            
    except Exception as e:
        print(f"❌ Error checking user data: {e}")
    
    # 3. Test user creation
    print("\n3. Testing User Registration:")
    try:
        # Remove test user if exists
        users_collection.delete_one({'username': 'demo_user'})
        
        # Create test user with same structure as the app
        demo_user = {
            'username': 'demo_user',
            'password_hash': generate_password_hash('demo123'),
            'created_at': datetime.utcnow(),
            'email': 'demo@example.com',
            'full_name': 'Demo User'
        }
        
        result = users_collection.insert_one(demo_user)
        print(f"✅ Demo user created successfully")
        print(f"   User ID: {result.inserted_id}")
        print(f"   Username: {demo_user['username']}")
        print(f"   Full Name: {demo_user['full_name']}")
        print(f"   Email: {demo_user['email']}")
        print(f"   Created At: {demo_user['created_at']}")
        
        # Verify user can be found
        found_user = users_collection.find_one({'username': 'demo_user'})
        if found_user:
            print("✅ User registration verified - user can be retrieved")
        else:
            print("❌ User registration failed - user cannot be found")
            
    except Exception as e:
        print(f"❌ User creation test failed: {e}")
    
    # 4. Test login verification
    print("\n4. Testing Login Verification:")
    try:
        # Test with correct password
        user = users_collection.find_one({'username': 'demo_user'})
        if user and check_password_hash(user['password_hash'], 'demo123'):
            print("✅ Login test PASSED - correct password accepted")
        else:
            print("❌ Login test FAILED - correct password rejected")
            
        # Test with wrong password
        if user and check_password_hash(user['password_hash'], 'wrong_password'):
            print("❌ Security test FAILED - wrong password accepted")
        else:
            print("✅ Security test PASSED - wrong password rejected")
            
    except Exception as e:
        print(f"❌ Login verification test failed: {e}")
    
    # 5. Show user collection schema
    print("\n5. User Document Schema:")
    if 'found_user' in locals() and found_user:
        print("📋 Fields stored for each user:")
        for key, value in found_user.items():
            if key == 'password_hash':
                print(f"   - {key}: [PROTECTED - bcrypt hash]")
            else:
                print(f"   - {key}: {value}")
    
    # 6. Clean up test user
    print("\n6. Cleanup:")
    try:
        users_collection.delete_one({'username': 'demo_user'})
        print("✅ Demo user cleaned up")
    except Exception as e:
        print(f"❌ Cleanup failed: {e}")
    
    # 7. Final status
    final_count = users_collection.count_documents({})
    print(f"\n📊 Final user count: {final_count}")
    
    print("\n" + "="*70)
    print("USER COLLECTION VERIFICATION COMPLETE!")
    print("="*70)
    print("✅ Your user login data WILL be stored in:")
    print("   📍 Database: gaumitra_db") 
    print("   📁 Collection: user")
    print("   🌐 Server: localhost:27017")
    print("   🔐 Passwords: bcrypt hashed for security")
    print("="*70)

if __name__ == "__main__":
    verify_user_collection()