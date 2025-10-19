#!/usr/bin/env python3
"""MongoDB Connection Diagnostic Script"""

import sys
from datetime import datetime
from werkzeug.security import generate_password_hash

print("="*60)
print("MongoDB Connection Diagnosis")
print("="*60)

# Test 1: Import pymongo
print("\n1. Testing PyMongo Import...")
try:
    from pymongo import MongoClient
    from bson import ObjectId
    print("✅ PyMongo imported successfully")
except ImportError as e:
    print(f"❌ PyMongo import failed: {e}")
    sys.exit(1)

# Test 2: Connect to MongoDB
print("\n2. Testing MongoDB Connection...")
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    # Force connection
    client.server_info()
    print("✅ Connected to MongoDB server")
    print(f"   Server version: {client.server_info()['version']}")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
    sys.exit(1)

# Test 3: List databases
print("\n3. Listing Databases...")
try:
    db_list = client.list_database_names()
    print(f"✅ Available databases: {db_list}")
    if 'gaumitra_db' in db_list:
        print("✅ gaumitra_db database exists")
    else:
        print("⚠️  gaumitra_db database doesn't exist (will be created)")
except Exception as e:
    print(f"❌ Error listing databases: {e}")

# Test 4: Access gaumitra_db
print("\n4. Testing Database Access...")
try:
    db = client['gaumitra_db']
    collection_list = db.list_collection_names()
    print(f"✅ gaumitra_db collections: {collection_list}")
except Exception as e:
    print(f"❌ Error accessing gaumitra_db: {e}")

# Test 5: Test write operations
print("\n5. Testing Write Operations...")
try:
    # Test user collection
    users_collection = db['user']
    test_user = {
        'username': 'test_connection',
        'password_hash': generate_password_hash('test123'),
        'created_at': datetime.utcnow(),
        'test_connection': True
    }
    result = users_collection.insert_one(test_user)
    print(f"✅ User insert successful: {result.inserted_id}")
    
    # Verify write
    found_user = users_collection.find_one({'username': 'test_connection'})
    if found_user:
        print("✅ User write/read verified")
    else:
        print("❌ User write verification failed")
    
    # Clean up
    users_collection.delete_one({'username': 'test_connection'})
    print("✅ Test data cleaned up")
    
except Exception as e:
    print(f"❌ Write operation failed: {e}")

# Test 6: Test uploads collection
print("\n6. Testing Uploads Collection...")
try:
    uploads_collection = db['uploads']
    test_upload = {
        'user_id': None,
        'username': 'test_connection',
        'image_path': './test/path.jpg',
        'original_filename': 'test.jpg',
        'predicted_breed': 'Test Breed',
        'uploaded_at': datetime.utcnow(),
        'test_connection': True
    }
    result = uploads_collection.insert_one(test_upload)
    print(f"✅ Upload insert successful: {result.inserted_id}")
    
    # Verify write
    found_upload = uploads_collection.find_one({'username': 'test_connection'})
    if found_upload:
        print("✅ Upload write/read verified")
    else:
        print("❌ Upload write verification failed")
    
    # Clean up
    uploads_collection.delete_one({'username': 'test_connection'})
    print("✅ Test upload data cleaned up")
    
except Exception as e:
    print(f"❌ Upload operation failed: {e}")

# Test 7: Test collection indexes
print("\n7. Testing Collection Indexes...")
try:
    users_indexes = list(users_collection.list_indexes())
    uploads_indexes = list(uploads_collection.list_indexes())
    
    print(f"✅ Users collection indexes: {len(users_indexes)}")
    for idx in users_indexes:
        print(f"   - {idx['name']}: {idx.get('key', {})}")
    
    print(f"✅ Uploads collection indexes: {len(uploads_indexes)}")
    for idx in uploads_indexes:
        print(f"   - {idx['name']}: {idx.get('key', {})}")
        
except Exception as e:
    print(f"❌ Index check failed: {e}")

# Test 8: Check current data
print("\n8. Checking Current Data...")
try:
    user_count = users_collection.count_documents({})
    upload_count = uploads_collection.count_documents({})
    breed_count = db['breeds'].count_documents({})
    
    print(f"📊 Current data counts:")
    print(f"   - Users: {user_count}")
    print(f"   - Uploads: {upload_count}")
    print(f"   - Breeds: {breed_count}")
    
    # Show recent uploads if any
    if upload_count > 0:
        print("\n📸 Recent uploads:")
        recent_uploads = uploads_collection.find().sort("uploaded_at", -1).limit(3)
        for upload in recent_uploads:
            print(f"   - {upload.get('original_filename', 'unknown')} -> {upload.get('predicted_breed', 'unknown')} ({upload.get('uploaded_at', 'unknown')})")
    
    # Show users if any
    if user_count > 0:
        print("\n👥 Registered users:")
        users = users_collection.find({}, {'username': 1, 'created_at': 1})
        for user in users:
            print(f"   - {user.get('username', 'unknown')} (created: {user.get('created_at', 'unknown')})")

except Exception as e:
    print(f"❌ Data check failed: {e}")

print("\n" + "="*60)
print("MongoDB Diagnosis Completed!")
print("="*60)