#!/usr/bin/env python3
"""Create a test user in the gaumitra_db.user collection"""

from pymongo import MongoClient
from datetime import datetime
from werkzeug.security import generate_password_hash

def create_test_user():
    print("="*60)
    print("Creating Test User in Gaumitra Database")
    print("="*60)
    
    # Connect to MongoDB
    try:
        client = MongoClient('mongodb://localhost:27017/')
        db = client['gaumitra_db']
        users_collection = db['user']
        print("✅ Connected to MongoDB")
        print("📍 Database: gaumitra_db")
        print("📁 Collection: user")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        return
    
    # Create test user
    test_user = {
        'username': 'testuser',
        'password_hash': generate_password_hash('password123'),
        'created_at': datetime.utcnow(),
        'email': 'test@gaumitra.com',
        'full_name': 'Test User'
    }
    
    try:
        # Check if user already exists
        existing_user = users_collection.find_one({'username': 'testuser'})
        if existing_user:
            print("⚠️  Test user 'testuser' already exists")
            print("   Deleting existing user first...")
            users_collection.delete_one({'username': 'testuser'})
        
        # Insert new user
        result = users_collection.insert_one(test_user)
        
        print("\n✅ Test user created successfully!")
        print("-" * 40)
        print(f"Username: {test_user['username']}")
        print(f"Password: password123")  # Only showing for demo purposes
        print(f"Full Name: {test_user['full_name']}")
        print(f"Email: {test_user['email']}")
        print(f"Created: {test_user['created_at']}")
        print(f"User ID: {result.inserted_id}")
        print("-" * 40)
        
        # Verify user was created
        created_user = users_collection.find_one({'username': 'testuser'})
        if created_user:
            print("✅ User verification successful - user exists in database")
        else:
            print("❌ User verification failed - user not found")
            
        # Show collection statistics
        total_users = users_collection.count_documents({})
        print(f"\n📊 Total users in collection: {total_users}")
        
        print("\n" + "="*60)
        print("You can now:")
        print("1. Login to the web app with username: testuser, password: password123")
        print("2. Use the user management tool: python manage_users.py")
        print("3. View users in MongoDB Compass at localhost:27017/gaumitra_db")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error creating user: {e}")

if __name__ == "__main__":
    create_test_user()