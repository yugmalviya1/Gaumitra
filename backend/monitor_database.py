#!/usr/bin/env python3
"""Real-time MongoDB monitoring script for Gaumitra"""

import time
from datetime import datetime
from pymongo import MongoClient
import json

def format_datetime(dt):
    """Format datetime for display"""
    if dt:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return "Unknown"

def monitor_database():
    print("="*80)
    print("GAUMITRA DATABASE REAL-TIME MONITOR")
    print("="*80)
    print("Database: gaumitra_db (localhost:27017)")
    print("Press Ctrl+C to stop monitoring")
    print("="*80)
    
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    db = client['gaumitra_db']
    
    users_collection = db['user']
    uploads_collection = db['uploads']
    breeds_collection = db['breeds']
    images_collection = db['images']
    
    # Track previous counts
    prev_users = 0
    prev_uploads = 0
    prev_breeds = 0
    prev_images = 0
    
    try:
        while True:
            # Clear screen (Windows)
            import os
            os.system('cls' if os.name == 'nt' else 'clear')
            
            # Current time
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"🕒 Last Updated: {current_time}")
            print("="*80)
            
            # Get current counts
            user_count = users_collection.count_documents({})
            upload_count = uploads_collection.count_documents({})
            breed_count = breeds_collection.count_documents({})
            image_count = images_collection.count_documents({})
            
            # Show counts with change indicators
            user_change = "📈" if user_count > prev_users else "📉" if user_count < prev_users else "➖"
            upload_change = "📈" if upload_count > prev_uploads else "📉" if upload_count < prev_uploads else "➖"
            breed_change = "📈" if breed_count > prev_breeds else "📉" if breed_count < prev_breeds else "➖"
            image_change = "📈" if image_count > prev_images else "📉" if image_count < prev_images else "➖"
            
            print("📊 COLLECTION COUNTS:")
            print(f"   👥 Users:    {user_count:4d} {user_change}")
            print(f"   📸 Uploads:  {upload_count:4d} {upload_change}")
            print(f"   🐄 Breeds:   {breed_count:4d} {breed_change}")
            print(f"   🖼️  Images:   {image_count:4d} {image_change}")
            print("-" * 80)
            
            # Show recent uploads (last 5)
            print("📸 RECENT UPLOADS:")
            try:
                recent_uploads = uploads_collection.find().sort("uploaded_at", -1).limit(5)
                uploads_list = list(recent_uploads)
                
                if uploads_list:
                    for i, upload in enumerate(uploads_list, 1):
                        username = upload.get('username', 'anonymous')
                        filename = upload.get('original_filename', 'unknown.jpg')
                        breed = upload.get('predicted_breed', 'Unknown')
                        uploaded_at = format_datetime(upload.get('uploaded_at'))
                        confidence = upload.get('confidence', 0)
                        source = upload.get('source', 'web')
                        
                        confidence_str = f" ({confidence:.1%})" if confidence > 0 else ""
                        source_icon = "🌐" if source == "web" else "🔌"
                        
                        print(f"   {i}. {source_icon} {username}: {filename} → {breed}{confidence_str}")
                        print(f"      ⏰ {uploaded_at}")
                else:
                    print("   No uploads yet")
                    
            except Exception as e:
                print(f"   Error fetching uploads: {e}")
            
            print("-" * 80)
            
            # Show registered users (last 5)
            print("👥 REGISTERED USERS:")
            try:
                recent_users = users_collection.find({}, {
                    'username': 1, 'created_at': 1, 'full_name': 1, 'email': 1
                }).sort("created_at", -1).limit(5)
                
                users_list = list(recent_users)
                if users_list:
                    for i, user in enumerate(users_list, 1):
                        username = user.get('username', 'unknown')
                        full_name = user.get('full_name', '')
                        email = user.get('email', '')
                        created_at = format_datetime(user.get('created_at'))
                        
                        name_str = f" ({full_name})" if full_name else ""
                        email_str = f" - {email}" if email else ""
                        
                        print(f"   {i}. {username}{name_str}{email_str}")
                        print(f"      ⏰ Registered: {created_at}")
                else:
                    print("   No registered users yet")
                    
            except Exception as e:
                print(f"   Error fetching users: {e}")
            
            print("="*80)
            print("🔄 Refreshing in 3 seconds... (Ctrl+C to stop)")
            
            # Update previous counts
            prev_users = user_count
            prev_uploads = upload_count
            prev_breeds = breed_count
            prev_images = image_count
            
            time.sleep(3)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Monitoring stopped by user")
        print("="*80)

if __name__ == "__main__":
    monitor_database()