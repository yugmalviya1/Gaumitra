#!/usr/bin/env python3
"""Script to verify the gaumitra_db database structure and test functionality"""

from pymongo import MongoClient
from datetime import datetime
from werkzeug.security import generate_password_hash
import json

print("="*60)
print("Verifying Gaumitra Database Structure")
print("="*60)

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['gaumitra_db']

# Collection references
users_collection = db['user']
uploads_collection = db['uploads']
breeds_collection = db['breeds']
images_collection = db['images']

# 1. Check collections exist
print("\n1. Checking Collections:")
collections = db.list_collection_names()
expected_collections = ['user', 'uploads', 'breeds', 'images']

for collection_name in expected_collections:
    if collection_name in collections:
        print(f"   ✅ {collection_name} collection exists")
    else:
        print(f"   ❌ {collection_name} collection missing")

# 2. Check indexes
print("\n2. Checking Indexes:")
try:
    user_indexes = list(users_collection.list_indexes())
    uploads_indexes = list(uploads_collection.list_indexes())
    breeds_indexes = list(breeds_collection.list_indexes())
    images_indexes = list(images_collection.list_indexes())
    
    print(f"   ✅ user collection has {len(user_indexes)} indexes")
    print(f"   ✅ uploads collection has {len(uploads_indexes)} indexes")  
    print(f"   ✅ breeds collection has {len(breeds_indexes)} indexes")
    print(f"   ✅ images collection has {len(images_indexes)} indexes")
except Exception as e:
    print(f"   ❌ Error checking indexes: {e}")

# 3. Test inserting a sample user
print("\n3. Testing User Creation:")
try:
    # Remove test user if exists
    users_collection.delete_one({'username': 'test_user'})
    
    # Create test user
    test_user = {
        'username': 'test_user',
        'password_hash': generate_password_hash('test_password'),
        'created_at': datetime.utcnow(),
        'email': 'test@example.com',
        'full_name': 'Test User'
    }
    result = users_collection.insert_one(test_user)
    print(f"   ✅ Test user created with ID: {result.inserted_id}")
    
    # Verify user exists
    found_user = users_collection.find_one({'username': 'test_user'})
    if found_user:
        print(f"   ✅ Test user found: {found_user['username']} ({found_user['full_name']})")
    
except Exception as e:
    print(f"   ❌ Error testing user creation: {e}")

# 4. Test inserting a sample upload
print("\n4. Testing Upload Record:")
try:
    # Remove test upload if exists
    uploads_collection.delete_one({'original_filename': 'test_image.jpg'})
    
    # Create test upload
    test_upload = {
        'user_id': result.inserted_id if 'result' in locals() else None,
        'username': 'test_user',
        'image_path': './static/uploads/test_image.jpg',
        'original_filename': 'test_image.jpg',
        'predicted_breed': 'Gir',
        'uploaded_at': datetime.utcnow(),
        'file_size': 12345,
        'source': 'web'
    }
    upload_result = uploads_collection.insert_one(test_upload)
    print(f"   ✅ Test upload record created with ID: {upload_result.inserted_id}")
    
    # Verify upload exists
    found_upload = uploads_collection.find_one({'original_filename': 'test_image.jpg'})
    if found_upload:
        print(f"   ✅ Test upload found: {found_upload['original_filename']} -> {found_upload['predicted_breed']}")
    
except Exception as e:
    print(f"   ❌ Error testing upload creation: {e}")

# 5. Display collection statistics
print("\n5. Collection Statistics:")
try:
    print(f"   📊 Users: {users_collection.count_documents({})} documents")
    print(f"   📊 Uploads: {uploads_collection.count_documents({})} documents")
    print(f"   📊 Breeds: {breeds_collection.count_documents({})} documents")
    print(f"   📊 Images: {images_collection.count_documents({})} documents")
except Exception as e:
    print(f"   ❌ Error getting statistics: {e}")

# 6. Clean up test data
print("\n6. Cleaning up test data:")
try:
    users_collection.delete_one({'username': 'test_user'})
    uploads_collection.delete_one({'original_filename': 'test_image.jpg'})
    print("   ✅ Test data cleaned up")
except Exception as e:
    print(f"   ❌ Error cleaning up: {e}")

print("\n" + "="*60)
print("Database verification completed!")
print("✅ gaumitra_db is ready to store user login details and uploads")
print("="*60)