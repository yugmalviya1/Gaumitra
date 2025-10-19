#!/usr/bin/env python3
"""Simple test script to check backend dependencies and basic functionality"""

import sys
print("Python version:", sys.version)
print("=" * 50)

# Test imports
try:
    print("Testing Flask import...")
    from flask import Flask
    print("✅ Flask imported successfully")
except ImportError as e:
    print("❌ Flask import failed:", e)

try:
    print("Testing PyMongo import...")
    from pymongo import MongoClient
    print("✅ PyMongo imported successfully")
except ImportError as e:
    print("❌ PyMongo import failed:", e)

try:
    print("Testing PyTorch import...")
    import torch
    print("✅ PyTorch imported successfully")
    print("CUDA available:", torch.cuda.is_available())
except ImportError as e:
    print("❌ PyTorch import failed:", e)

try:
    print("Testing Gemini AI import...")
    import google.generativeai as genai
    print("✅ Gemini AI imported successfully")
except ImportError as e:
    print("❌ Gemini AI import failed:", e)

print("=" * 50)

# Test MongoDB connection
try:
    print("Testing MongoDB connection...")
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    client.server_info()  # Will raise exception if can't connect
    print("✅ MongoDB connection successful")
except Exception as e:
    print("❌ MongoDB connection failed:", e)

print("=" * 50)

# Test model files
import os
if os.path.exists('breeds_info.json'):
    print("✅ breeds_info.json found")
else:
    print("❌ breeds_info.json not found")

if os.path.exists('best_model_final.pth'):
    print("✅ best_model_final.pth found")
else:
    print("❌ best_model_final.pth not found")

print("=" * 50)
print("Backend test completed!")