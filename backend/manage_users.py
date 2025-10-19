#!/usr/bin/env python3
"""User Management Tool for Gaumitra Database"""

from pymongo import MongoClient
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import getpass
import sys

def connect_to_db():
    """Connect to MongoDB and return the users collection"""
    try:
        client = MongoClient('mongodb://localhost:27017/')
        db = client['gaumitra_db']
        return db['user']
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        return None

def list_users(users_collection):
    """List all users in the database"""
    try:
        users = list(users_collection.find({}, {
            'username': 1, 
            'created_at': 1, 
            'full_name': 1, 
            'email': 1
        }).sort("created_at", -1))
        
        if not users:
            print("📭 No users found in the database")
            return
            
        print(f"\n👥 Found {len(users)} user(s):")
        print("-" * 80)
        
        for i, user in enumerate(users, 1):
            username = user.get('username', 'unknown')
            full_name = user.get('full_name', '')
            email = user.get('email', '')
            created_at = user.get('created_at', 'unknown')
            
            print(f"{i}. Username: {username}")
            if full_name:
                print(f"   Full Name: {full_name}")
            if email:
                print(f"   Email: {email}")
            print(f"   Created: {created_at}")
            print(f"   ID: {user['_id']}")
            print("-" * 40)
            
    except Exception as e:
        print(f"❌ Error listing users: {e}")

def create_user(users_collection):
    """Create a new user"""
    print("\n🆕 Creating New User")
    print("=" * 40)
    
    try:
        # Get user input
        username = input("Enter username: ").strip()
        if not username:
            print("❌ Username cannot be empty")
            return
            
        # Check if username already exists
        if users_collection.find_one({'username': username}):
            print(f"❌ Username '{username}' already exists")
            return
            
        full_name = input("Enter full name (optional): ").strip()
        email = input("Enter email (optional): ").strip()
        
        # Get password
        while True:
            password = getpass.getpass("Enter password: ")
            if len(password) < 6:
                print("❌ Password must be at least 6 characters long")
                continue
                
            confirm_password = getpass.getpass("Confirm password: ")
            if password != confirm_password:
                print("❌ Passwords don't match")
                continue
                
            break
        
        # Create user document
        user_doc = {
            'username': username,
            'password_hash': generate_password_hash(password),
            'created_at': datetime.utcnow(),
            'email': email if email else '',
            'full_name': full_name if full_name else ''
        }
        
        # Insert user
        result = users_collection.insert_one(user_doc)
        
        print(f"\n✅ User created successfully!")
        print(f"   Username: {username}")
        print(f"   Full Name: {full_name if full_name else 'Not provided'}")
        print(f"   Email: {email if email else 'Not provided'}")
        print(f"   User ID: {result.inserted_id}")
        print(f"   Created: {user_doc['created_at']}")
        
    except KeyboardInterrupt:
        print("\n❌ User creation cancelled")
    except Exception as e:
        print(f"❌ Error creating user: {e}")

def delete_user(users_collection):
    """Delete a user"""
    print("\n🗑️  Delete User")
    print("=" * 40)
    
    try:
        username = input("Enter username to delete: ").strip()
        if not username:
            print("❌ Username cannot be empty")
            return
            
        # Find user
        user = users_collection.find_one({'username': username})
        if not user:
            print(f"❌ User '{username}' not found")
            return
            
        # Show user details
        print(f"\nFound user:")
        print(f"   Username: {user.get('username')}")
        print(f"   Full Name: {user.get('full_name', 'Not provided')}")
        print(f"   Email: {user.get('email', 'Not provided')}")
        print(f"   Created: {user.get('created_at')}")
        
        # Confirm deletion
        confirm = input(f"\nAre you sure you want to delete '{username}'? (yes/no): ").strip().lower()
        if confirm not in ['yes', 'y']:
            print("❌ Deletion cancelled")
            return
            
        # Delete user
        result = users_collection.delete_one({'username': username})
        
        if result.deleted_count > 0:
            print(f"✅ User '{username}' deleted successfully")
        else:
            print(f"❌ Failed to delete user '{username}'")
            
    except KeyboardInterrupt:
        print("\n❌ Deletion cancelled")
    except Exception as e:
        print(f"❌ Error deleting user: {e}")

def test_login(users_collection):
    """Test user login"""
    print("\n🔐 Test User Login")
    print("=" * 40)
    
    try:
        username = input("Enter username: ").strip()
        if not username:
            print("❌ Username cannot be empty")
            return
            
        password = getpass.getpass("Enter password: ")
        
        # Find user
        user = users_collection.find_one({'username': username})
        if not user:
            print(f"❌ User '{username}' not found")
            return
            
        # Check password
        if check_password_hash(user['password_hash'], password):
            print(f"✅ Login successful for '{username}'")
            print(f"   Full Name: {user.get('full_name', 'Not provided')}")
            print(f"   Email: {user.get('email', 'Not provided')}")
            print(f"   Last login test: {datetime.utcnow()}")
        else:
            print(f"❌ Invalid password for '{username}'")
            
    except KeyboardInterrupt:
        print("\n❌ Login test cancelled")
    except Exception as e:
        print(f"❌ Error testing login: {e}")

def main():
    print("="*80)
    print("GAUMITRA USER MANAGEMENT TOOL")
    print("="*80)
    print("Database: gaumitra_db | Collection: user | Server: localhost:27017")
    print("="*80)
    
    # Connect to database
    users_collection = connect_to_db()
    if not users_collection:
        return
        
    while True:
        print("\nChoose an option:")
        print("1. List all users")
        print("2. Create new user") 
        print("3. Delete user")
        print("4. Test user login")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            list_users(users_collection)
        elif choice == '2':
            create_user(users_collection)
        elif choice == '3':
            delete_user(users_collection)
        elif choice == '4':
            test_login(users_collection)
        elif choice == '5':
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-5.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")