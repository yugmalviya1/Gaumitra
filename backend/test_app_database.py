#!/usr/bin/env python3
"""Test application database operations"""

import requests
import json
import time
from datetime import datetime
from pymongo import MongoClient

def test_api_endpoints():
    print("="*60)
    print("Testing Gaumitra Application Database Operations")
    print("="*60)
    
    # Connect to database for monitoring
    client = MongoClient('mongodb://localhost:27017/')
    db = client['gaumitra_db']
    uploads_collection = db['uploads']
    
    base_url = "http://localhost:5000"
    
    # Test 1: Check if backend is running
    print("\n1. Testing Backend Connection...")
    try:
        response = requests.get(f"{base_url}", timeout=5)
        print(f"✅ Backend is responding (Status: {response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend not responding: {e}")
        print("Please make sure the Flask backend is running on port 5000")
        return
    
    # Get initial count
    initial_count = uploads_collection.count_documents({})
    print(f"📊 Initial uploads count: {initial_count}")
    
    # Test 2: Test chat API (should not create database entries)
    print("\n2. Testing Chat API...")
    try:
        chat_data = {
            "messages": [
                {"role": "user", "content": "Tell me about Gir cattle"}
            ]
        }
        response = requests.post(f"{base_url}/api/chat", 
                               json=chat_data, 
                               headers={'Content-Type': 'application/json'},
                               timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Chat API working")
                reply = result.get('reply', '')[:100]
                print(f"   Response preview: {reply}...")
            else:
                print(f"❌ Chat API error: {result.get('error')}")
        else:
            print(f"❌ Chat API HTTP error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Chat API test failed: {e}")
    
    # Test 3: Test image prediction API (should create database entry)
    print("\n3. Testing Image Prediction API...")
    try:
        # Create a dummy image file for testing
        import io
        from PIL import Image
        
        # Create a simple test image
        img = Image.new('RGB', (224, 224), color='red')
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        
        files = {'image': ('test_cow.jpg', img_buffer, 'image/jpeg')}
        
        print("   Sending test image to prediction API...")
        response = requests.post(f"{base_url}/api/predict", 
                               files=files, 
                               timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Prediction API working")
                breed = result.get('prediction', {}).get('breedName', 'Unknown')
                confidence = result.get('prediction', {}).get('confidence', 0)
                upload_id = result.get('uploadId', 'Unknown')
                print(f"   Predicted breed: {breed}")
                print(f"   Confidence: {confidence:.1%}")
                print(f"   Upload ID: {upload_id}")
                
                # Check if database was updated
                time.sleep(1)  # Give database a moment to update
                new_count = uploads_collection.count_documents({})
                if new_count > initial_count:
                    print(f"✅ Database updated! New count: {new_count} (was {initial_count})")
                    
                    # Show the latest upload
                    latest_upload = uploads_collection.find().sort("uploaded_at", -1).limit(1)
                    for upload in latest_upload:
                        print(f"   Latest upload: {upload.get('original_filename')} -> {upload.get('predicted_breed')}")
                        print(f"   Uploaded by: {upload.get('username')} at {upload.get('uploaded_at')}")
                else:
                    print(f"⚠️  Database count unchanged: {new_count}")
                    
            else:
                print(f"❌ Prediction API error: {result.get('error')}")
        else:
            print(f"❌ Prediction API HTTP error: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Prediction API test failed: {e}")
    
    # Test 4: Show all uploads from database
    print("\n4. Current Database State...")
    try:
        final_count = uploads_collection.count_documents({})
        print(f"📊 Final uploads count: {final_count}")
        
        if final_count > 0:
            print("\n📸 All uploads in database:")
            all_uploads = uploads_collection.find().sort("uploaded_at", -1)
            for i, upload in enumerate(all_uploads, 1):
                username = upload.get('username', 'unknown')
                filename = upload.get('original_filename', 'unknown')
                breed = upload.get('predicted_breed', 'unknown')
                uploaded_at = upload.get('uploaded_at', 'unknown')
                source = upload.get('source', 'unknown')
                
                print(f"   {i}. {username} uploaded {filename}")
                print(f"      → Predicted: {breed}")
                print(f"      → Time: {uploaded_at}")
                print(f"      → Source: {source}")
                print()
        else:
            print("   No uploads in database")
            
    except Exception as e:
        print(f"❌ Database query failed: {e}")
    
    print("="*60)
    print("Database operation testing completed!")
    print("="*60)

if __name__ == "__main__":
    test_api_endpoints()