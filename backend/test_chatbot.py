#!/usr/bin/env python3
"""Test script for AI chatbot functionality"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure Gemini AI
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyCvhKqRaA8KQO_wEAeWeNCX30dMiP1M6DA')
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Gemini model
try:
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
    print("✅ Gemini AI model initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize Gemini AI: {e}")
    gemini_model = None

# Load breed info
try:
    with open('breeds_info.json') as f:
        breeds_info = json.load(f)
    print(f"✅ Loaded {len(breeds_info)} breeds from breeds_info.json")
except FileNotFoundError:
    print("❌ breeds_info.json not found")
    breeds_info = {}

@app.route('/')
def home():
    return jsonify({
        "message": "Gaumitra AI Chatbot Test Server",
        "status": "running",
        "gemini_available": gemini_model is not None,
        "breeds_loaded": len(breeds_info)
    })

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Test chat endpoint with Gemini AI integration."""
    try:
        data = request.get_json(silent=True) or {}
        messages = data.get('messages', [])
        
        if not isinstance(messages, list) or len(messages) == 0:
            return jsonify({"success": False, "error": "messages array required"}), 400

        user_content = ""
        # Find last user message
        for m in reversed(messages):
            if isinstance(m, dict) and m.get('role') == 'user':
                user_content = str(m.get('content', '')).strip()
                break

        if not user_content:
            return jsonify({"success": False, "error": "no user message"}), 400

        print(f"Received user message: {user_content}")

        # System prompt for voice and text interactions
        system_prompt = f"""You are Gaumitra, an expert AI assistant specializing in Indian bovine breeds and cattle management. You can communicate in Hindi, English, and other Indian languages.

Key capabilities:
- Identify and provide detailed information about Indian cattle breeds
- Answer questions about milk yield, breeding, nutrition, health, and management
- Provide practical farming advice and tips
- Help with breed selection based on climate, purpose, and region
- Explain modern dairy farming techniques

Guidelines:
- Respond in the same language as the user's question (Hindi, English, etc.)
- Be conversational and helpful, especially for voice interactions
- Use clear, simple language that's easy to understand when spoken
- Provide specific, actionable advice
- Include relevant breed names, numbers, and practical tips

Current available breeds: {", ".join(list(breeds_info.keys())[:10])}... (and {len(breeds_info)} total)

Respond naturally and helpfully to any question about cattle, breeds, farming, or this application in the user's preferred language."""

        # Use Gemini AI if available
        if gemini_model:
            try:
                # Generate response using Gemini
                response = gemini_model.generate_content(
                    f"{system_prompt}\n\nUser: {user_content}",
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.4,
                        max_output_tokens=500,
                        top_p=0.8,
                        top_k=40
                    )
                )
                
                reply = response.text.strip()
                print(f"Gemini response: {reply[:100]}...")
                return jsonify({"success": True, "reply": reply, "source": "gemini"})
                
            except Exception as e:
                print(f"Gemini API error: {e}")
                # Fall through to local fallback

        # Local fallback response
        query = user_content.lower()
        
        # Check for specific breed mentions
        best_match = None
        breed_confidence = 0
        
        for breed in breeds_info.keys():
            breed_lower = breed.lower()
            if breed_lower in query:
                if len(breed_lower) > breed_confidence:
                    best_match = breed
                    breed_confidence = len(breed_lower)

        if best_match:
            info = breeds_info.get(best_match, {})
            reply = f"Here's information about {best_match} cattle breed:\\n\\n"
            reply += f"📋 **Description:** {info.get('description','N/A')}\\n\\n"
            reply += f"🎯 **Purpose:** {info.get('purpose','N/A')}\\n\\n"
            reply += f"🥛 **Milk Yield:** {info.get('milk_yield','N/A')}\\n\\n"
            reply += "This is a fallback response. For better answers, ensure Gemini AI is working."
        else:
            reply = f"I'm here to help with cattle breeds and farming! I have information on {len(breeds_info)} breeds. Ask me about specific breeds like 'Gir', 'Sahiwal', or 'Holstein Friesian'. This is a fallback response - Gemini AI integration may not be working properly."
        
        return jsonify({"success": True, "reply": reply, "source": "local"})
        
    except Exception as e:
        print(f"Chat API error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    print("Starting Gaumitra AI Chatbot Test Server...")
    print(f"Gemini AI available: {gemini_model is not None}")
    print(f"Breeds loaded: {len(breeds_info)}")
    print("Server will run on http://localhost:5001")
    app.run(debug=True, port=5001)