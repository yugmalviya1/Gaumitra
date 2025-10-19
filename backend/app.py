import os
from datetime import datetime
from functools import wraps

# --- Core Flask & Web App Imports ---
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import click

# --- Database Imports ---
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from bson import ObjectId

# --- ML Model Imports ---
from PIL import Image
import torch
import torchvision.transforms as transforms
import timm
import json
from flask_cors import CORS
import requests

# --- Gemini AI Imports ---
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =============================================================================
# 1. APPLICATION SETUP & CONFIGURATION
# =============================================================================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-super-secret-key-change-this' # IMPORTANT: Change for production
app.config['UPLOAD_FOLDER'] = './static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Enable CORS for API routes (allow SPA on Vite dev server)
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}}, supports_credentials=True)

# =============================================================================
# GEMINI AI CONFIGURATION
# =============================================================================
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyCvhKqRaA8KQO_wEAeWeNCX30dMiP1M6DA')
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Gemini model
try:
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
    print("✅ Gemini AI model initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize Gemini AI: {e}")
    gemini_model = None

# =============================================================================
# 2. DATABASE CONNECTION & SETUP
# =============================================================================
client = MongoClient('mongodb://localhost:27017/')
db = client['gaumitra_db']  # Updated to use gaumitra_db

# Collection references for better organization
users_collection = db['user']      # Store login details in 'user' collection
uploads_collection = db['uploads'] # Store uploaded images in 'uploads' collection
breeds_collection = db['breeds']   # Store breed information
images_collection = db['images']   # Store breed image references

@app.cli.command("init-db")
def init_db_command():
    """CLI command to initialize the database with sample data."""
    print("Initializing the gaumitra_db database...")
    for collection in db.list_collection_names():
        db[collection].drop()

    # Create collections with proper names
    users_collection.create_index("username", unique=True)  # Ensure unique usernames
    uploads_collection.create_index("uploaded_at")  # Index for sorting by upload time
    breeds_collection.create_index("breed_name", unique=True)  # Unique breed names
    images_collection.create_index("breed_id")  # Index for breed lookup
    
    print("✅ Database collections created in gaumitra_db:")
    print("   - user (for login details)")
    print("   - uploads (for uploaded images)")
    print("   - breeds (for breed information)")
    print("   - images (for breed image references)")

@app.cli.command("import-images")
@click.command(help="Imports breed images from the data directory into the database.")
def import_images_command():
    """
    Scans the data directory, populates the 'breeds' collection,
    and then populates the 'images' collection with file paths,
    linking them to the correct breed.
    """
    print("Starting image import process...")
    
    # Define the root directory where breed folders are located
    image_root_dir = os.path.join('data', 'Indian_bovine_breeds')
    
    if not os.path.exists(image_root_dir):
        print(f"Error: Directory not found at '{image_root_dir}'. Please check the path.")
        return

    # Clear existing collections for a clean import
    breeds_collection.drop()
    images_collection.drop()
    print("-> Cleared existing 'breeds' and 'images' collections.")

    total_breeds = 0
    total_images = 0

    # Iterate through each item in the root directory
    for breed_name in os.listdir(image_root_dir):
        breed_path = os.path.join(image_root_dir, breed_name)
        
        # Check if it's a directory (i.e., a breed folder)
        if os.path.isdir(breed_path):
            total_breeds += 1
            images_in_breed = 0
            
            # 1. Create a document for this breed in the 'breeds' collection
            breed_doc = {
                "breed_name": breed_name,
                "description": "No description available." # You can update this later
            }
            result = breeds_collection.insert_one(breed_doc)
            breed_id = result.inserted_id # Get the unique ID for this new breed

            # 2. Now, iterate through all files in this breed's folder
            for filename in os.listdir(breed_path):
                # Check if the file is a common image type
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    image_path = os.path.join(breed_path, filename)
                    
                    # 3. Create a document for this image in the 'images' collection
                    image_doc = {
                        "breed_id": breed_id,       # Link to the breeds collection
                        "breed_name": breed_name,   # Store name for convenience
                        "image_path": image_path.replace("\\", "/") # Standardize path separators
                    }
                    images_collection.insert_one(image_doc)
                    images_in_breed += 1
                    total_images += 1
            
            print(f"-> Processed breed: '{breed_name}' ({images_in_breed} images)")

    print("\n------------------------------------")
    print("✅ Image import complete!")
    print(f"Total breeds imported: {total_breeds}")
    print(f"Total images imported: {total_images}")
    print("------------------------------------")

@app.cli.command("update-breeds")
@click.command(help="Updates the breeds collection with details from breeds_info.json.")
def update_breeds_command():
    """
    Loads data from breeds_info.json and updates the corresponding
    documents in the 'breeds' collection.
    """
    print("Starting breed information update process...")

    # --- Load Breed Info from JSON file ---
    try:
        with open('breeds_info.json') as f:
            breeds_info = json.load(f)
        print(f"-> Successfully loaded {len(breeds_info)} breeds from breeds_info.json.")
    except FileNotFoundError:
        print("Error: breeds_info.json not found. Please ensure it is in the project directory.")
        return
    except json.JSONDecodeError:
        print("Error: Could not parse breeds_info.json. Please check its format.")
        return

    updated_count = 0
    not_found_count = 0

    # Iterate through each breed in the JSON file
    for breed_name, details in breeds_info.items():
        # Find the corresponding breed in the database
        result = breeds_collection.update_one(
            {'breed_name': breed_name},  # The filter to find the correct document
            {'$set': {                 # The $set operator updates fields or adds them if they don't exist
                'description': details.get('description', 'N/A'),
                'purpose': details.get('purpose', 'N/A'),
                'milk_yield': details.get('milk_yield', 'N/A'),
                'region': details.get('region', 'N/A'),
                'physical_traits': details.get('physical_traits', 'N/A'),
                'management_tips': details.get('management_tips', 'N/A')
            }}
        )

        if result.matched_count > 0:
            updated_count += 1
        else:
            not_found_count += 1
            print(f"   - Warning: Breed '{breed_name}' from JSON not found in the database. It was skipped.")

    print("\n------------------------------------")
    print("✅ Breed update process complete!")
    print(f"Successfully updated: {updated_count} breeds.")
    if not_found_count > 0:
        print(f"Breeds skipped (not in DB): {not_found_count}.")
    print("------------------------------------")

# =============================================================================
# 3. MACHINE LEARNING MODEL SETUP
# =============================================================================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {DEVICE}")

# --- Load Breed Info and Classes ---
try:
    with open('breeds_info.json') as f:
        breeds_info = json.load(f)
    classes = list(breeds_info.keys())
    NUM_CLASSES = len(classes)
except FileNotFoundError:
    print("ERROR: breeds_info.json not found. Please place it in the project directory.")
    breeds_info = {}
    classes = []
    NUM_CLASSES = 0

# --- Load the Model ---
MODEL_PATH = 'best_model_final.pth'

def load_model():
    if not os.path.exists(MODEL_PATH) or NUM_CLASSES == 0:
        print("ERROR: Model file not found or classes not loaded. Model not loaded.")
        return None
    model = timm.create_model('convnext_tiny', pretrained=False, num_classes=NUM_CLASSES)
    checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.to(DEVICE)
    model.eval()
    print("✅ Model loaded successfully.")
    return model

model = load_model()

# --- Image Preprocessing Function ---
def preprocess_image(image):
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    return transform(image).unsqueeze(0).to(DEVICE)

# =============================================================================
# 4. USER AUTHENTICATION & SESSIONS
# =============================================================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = users_collection.find_one({'username': username})

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = str(user['_id'])
            session['username'] = user['username']
            flash('You were successfully logged in!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if users_collection.find_one({'username': username}):
            flash('Username already exists.', 'danger')
        else:
            hashed_password = generate_password_hash(password)
            # Create user document with additional fields
            user_doc = {
                'username': username, 
                'password_hash': hashed_password,
                'created_at': datetime.utcnow(),
                'email': request.form.get('email', ''),  # Optional email field
                'full_name': request.form.get('full_name', '')  # Optional full name field
            }
            users_collection.insert_one(user_doc)
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route("/logout")
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# =============================================================================
# 5. CORE APPLICATION ROUTES
# =============================================================================
@app.route("/")
@login_required
def index():
    """Renders the main upload page."""
    return render_template('index.html')

@app.route("/predict", methods=['POST'])
@login_required
def predict():
    """Handles image upload, prediction, and database logging."""
    if 'image' not in request.files or not request.files['image'].filename:
        flash('No image selected!', 'danger')
        return redirect(url_for('index'))

    if not model:
        flash('Model is not loaded. Cannot perform prediction.', 'danger')
        return redirect(url_for('index'))

    img_file = request.files['image']
    filename = secure_filename(img_file.filename)
    img_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    img_file.save(img_path)

    try:
        # Load and preprocess image for prediction
        image = Image.open(img_path).convert('RGB')
        img_tensor = preprocess_image(image)

        # Get prediction from the model
        with torch.no_grad():
            outputs = model(img_tensor)
            predicted_idx = torch.argmax(outputs, 1).item()
            predicted_class = classes[predicted_idx]

        # Log the upload and prediction to the database
        upload_record = {
            "user_id": ObjectId(session['user_id']),
            "username": session['username'],  # Store username for easier querying
            "image_path": img_path,
            "original_filename": img_file.filename,
            "predicted_breed": predicted_class,
            "uploaded_at": datetime.utcnow(),
            "file_size": os.path.getsize(img_path) if os.path.exists(img_path) else 0
        }
        result = uploads_collection.insert_one(upload_record)
        
        # Redirect to a page showing the result
        return redirect(url_for('show_result', upload_id=str(result.inserted_id)))

    except Exception as e:
        flash(f'An error occurred during prediction: {e}', 'danger')
        return redirect(url_for('index'))


@app.route("/result/<upload_id>")
@login_required
def show_result(upload_id):
    """Displays the result of a specific upload."""
    try:
        upload = uploads_collection.find_one({'_id': ObjectId(upload_id)})
        if not upload or str(upload['user_id']) != session['user_id']:
            flash('Result not found or you do not have permission to view it.', 'danger')
            return redirect(url_for('index'))
        
        prediction = upload['predicted_breed']
        prediction_info = breeds_info.get(prediction, {"description": "No information available for this breed."})
        image_path = upload['image_path']

        return render_template('result.html',
                               prediction=prediction,
                               prediction_info=prediction_info,
                               image_path=image_path)
    except Exception:
        flash('Invalid result ID.', 'danger')
        return redirect(url_for('index'))


@app.route("/api/predict", methods=['POST'])
def api_predict():
    """JSON API to handle image upload and return prediction data."""
    try:
        if 'image' not in request.files or not request.files['image'].filename:
            return jsonify({"success": False, "error": "No image uploaded"}), 400

        if not model:
            return jsonify({"success": False, "error": "Model is not loaded on server"}), 503

        img_file = request.files['image']
        filename = secure_filename(img_file.filename)
        img_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        img_file.save(img_path)

        image = Image.open(img_path).convert('RGB')
        img_tensor = preprocess_image(image)

        with torch.no_grad():
            outputs = model(img_tensor)
            probabilities = torch.softmax(outputs, dim=1)[0]
            predicted_idx = torch.argmax(probabilities).item()
            predicted_class = classes[predicted_idx]
            confidence = float(probabilities[predicted_idx].item())

        prediction_info = breeds_info.get(predicted_class, {})

        # Save upload record to MongoDB (no auth/session required for API)
        upload_record = {
            "user_id": None,
            "username": "api_user",  # Identify API uploads
            "image_path": img_path,
            "original_filename": img_file.filename,
            "predicted_breed": predicted_class,
            "confidence": confidence,
            "uploaded_at": datetime.utcnow(),
            "file_size": os.path.getsize(img_path) if os.path.exists(img_path) else 0,
            "source": "api"  # Mark as API upload
        }
        result = uploads_collection.insert_one(upload_record)

        return jsonify({
            "success": True,
            "prediction": {
                "breedName": predicted_class,
                "confidence": confidence
            },
            "info": prediction_info,
            "imagePath": img_path,
            "uploadId": str(result.inserted_id)
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/chat", methods=['POST'])
def api_chat():
    """Enhanced chat endpoint with Gemini AI integration and voice support."""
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

        # Enhanced system prompt for voice and text interactions with multilingual support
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
- If asked about app features, explain the photo identification and breed information capabilities
- Always be encouraging and supportive of farmers' questions
- For Hindi queries, use appropriate Hindi terms for cattle breeds and farming concepts

Current available breeds: {", ".join(breeds_info.keys())}

Respond naturally and helpfully to any question about cattle, breeds, farming, or this application in the user's preferred language."""

        # Use Gemini AI if available
        if gemini_model:
            try:
                # Prepare conversation history for Gemini
                conversation_history = []
                for msg in messages:
                    if msg.get('role') == 'user':
                        conversation_history.append(f"User: {msg.get('content', '')}")
                    elif msg.get('role') == 'assistant':
                        conversation_history.append(f"Assistant: {msg.get('content', '')}")
                
                # Create the full prompt with context
                full_prompt = f"{system_prompt}\n\nConversation History:\n" + "\n".join(conversation_history[-6:])  # Last 6 messages for context
                
                # Generate response using Gemini
                response = gemini_model.generate_content(
                    full_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.4,
                        max_output_tokens=500,
                        top_p=0.8,
                        top_k=40
                    )
                )
                
                reply = response.text.strip()
                return jsonify({"success": True, "reply": reply})
                
            except Exception as e:
                print(f"Gemini API error: {e}")
                # Fall through to local fallback

        # Enhanced local knowledge base with better matching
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
            # Also check for partial matches
            elif any(word in query for word in breed_lower.split()):
                if len(breed_lower) > breed_confidence:
                    best_match = breed
                    breed_confidence = len(breed_lower)

        if best_match:
            info = breeds_info.get(best_match, {})
            
            # Detect if query is in Hindi and respond accordingly
            hindi_keywords = ['गाय', 'पशु', 'दूध', 'नस्ल', 'कैसे', 'क्या', 'कहाँ', 'कब', 'क्यों', 'कौन', 'गिर', 'साहिवाल', 'होल्स्टीन']
            is_hindi_query = any(keyword in user_content.lower() for keyword in hindi_keywords)
            
            if is_hindi_query:
                reply = f"{best_match} नस्ल के बारे में विस्तृत जानकारी:\n\n"
                reply += f"📋 **विवरण:** {info.get('description','उपलब्ध नहीं')}\n\n"
                reply += f"🎯 **मुख्य उद्देश्य:** {info.get('purpose','उपलब्ध नहीं')}\n\n"
                reply += f"🥛 **दूध उत्पादन:** {info.get('milk_yield','उपलब्ध नहीं')}\n\n"
                reply += f"🌍 **मूल क्षेत्र:** {info.get('region','उपलब्ध नहीं')}\n\n"
                reply += f"🔍 **शारीरिक विशेषताएं:** {info.get('physical_traits','उपलब्ध नहीं')}\n\n"
                reply += f"💡 **प्रबंधन सुझाव:** {info.get('management_tips','उपलब्ध नहीं')}\n\n"
                reply += "क्या आप इस नस्ल के बारे में और जानना चाहते हैं या अन्य पशु नस्लों के बारे में पूछना चाहते हैं?"
            else:
                reply = f"Here's detailed information about {best_match} cattle breed:\n\n"
                reply += f"📋 **Description:** {info.get('description','N/A')}\n\n"
                reply += f"🎯 **Primary Purpose:** {info.get('purpose','N/A')}\n\n"
                reply += f"🥛 **Milk Yield:** {info.get('milk_yield','N/A')}\n\n"
                reply += f"🌍 **Native Region:** {info.get('region','N/A')}\n\n"
                reply += f"🔍 **Physical Traits:** {info.get('physical_traits','N/A')}\n\n"
                reply += f"💡 **Management Tips:** {info.get('management_tips','N/A')}\n\n"
                reply += "Would you like to know more about this breed or ask about other cattle breeds?"
        else:
            # Check for general queries with Hindi support
            hindi_keywords = ['गाय', 'पशु', 'दूध', 'नस्ल', 'कैसे', 'क्या', 'कहाँ', 'कब', 'क्यों', 'कौन', 'गिर', 'साहिवाल', 'होल्स्टीन']
            is_hindi_query = any(keyword in user_content.lower() for keyword in hindi_keywords)
            
            if any(word in query for word in ['milk', 'yield', 'production', 'dairy', 'दूध', 'उत्पादन']):
                if is_hindi_query:
                    reply = "मैं दूध उत्पादन के सवालों में मदद कर सकता हूं! अलग-अलग नस्लों का दूध उत्पादन अलग होता है:\n\n"
                    for breed, info in list(breeds_info.items())[:5]:  # Show top 5
                        reply += f"• **{breed}**: {info.get('milk_yield', 'उपलब्ध नहीं')}\n"
                    reply += "\nकिसी विशेष नस्ल के बारे में विस्तृत जानकारी के लिए पूछें, या अपने पशु की पहचान के लिए फोटो अपलोड करें!"
                else:
                    reply = "I can help with milk production questions! Different breeds have varying milk yields:\n\n"
                    for breed, info in list(breeds_info.items())[:5]:  # Show top 5
                        reply += f"• **{breed}**: {info.get('milk_yield', 'N/A')}\n"
                    reply += "\nAsk about a specific breed for detailed information, or upload a photo to identify your cattle!"
            elif any(word in query for word in ['breed', 'breeds', 'cattle', 'cow', 'cows', 'नस्ल', 'गाय', 'पशु']):
                if is_hindi_query:
                    reply = "मैं पशु नस्लों की जानकारी में मदद कर सकता हूं! यहां कुछ लोकप्रिय भारतीय नस्लें हैं:\n\n"
                    for breed in list(breeds_info.keys())[:8]:  # Show first 8 breeds
                        reply += f"• {breed}\n"
                    reply += f"\nमेरे पास {len(breeds_info)} नस्लों की जानकारी है। किसी विशेष नस्ल के बारे में पूछें, या तुरंत पहचान के लिए फोटो अपलोड करें!"
                else:
                    reply = "I can help with cattle breed information! Here are some popular Indian breeds:\n\n"
                    for breed in list(breeds_info.keys())[:8]:  # Show first 8 breeds
                        reply += f"• {breed}\n"
                    reply += f"\nI have information on {len(breeds_info)} breeds total. Ask about any specific breed, or upload a photo for instant identification!"
            elif any(word in query for word in ['help', 'what', 'how', 'app', 'feature', 'मदद', 'कैसे', 'क्या', 'ऐप']):
                if is_hindi_query:
                    reply = "मैं गौमित्र हूं, आपका पशु नस्ल पहचान सहायक! यहां मैं क्या कर सकता हूं:\n\n"
                    reply += "🔍 **नस्ल पहचान**: पशु नस्लों की पहचान के लिए फोटो अपलोड करें\n"
                    reply += "📚 **नस्ल जानकारी**: किसी भी भारतीय पशु नस्ल की विस्तृत जानकारी प्राप्त करें\n"
                    reply += "💬 **आवाज और टेक्स्ट चैट**: किसी भी भाषा में सवाल पूछें\n"
                    reply += "🌍 **बहुभाषी समर्थन**: मैं कई भाषाएं समझता हूं\n\n"
                    reply += "कोशिश करें: 'गिर गाय के बारे में बताएं' या 'साहिवाल का दूध उत्पादन क्या है?'"
                else:
                    reply = "I'm Gaumitra, your cattle breed identification assistant! Here's what I can do:\n\n"
                    reply += "🔍 **Breed Identification**: Upload a photo to identify cattle breeds\n"
                    reply += "📚 **Breed Information**: Get detailed info about any Indian cattle breed\n"
                    reply += "💬 **Voice & Text Chat**: Ask questions in any language\n"
                    reply += "🌍 **Multi-language Support**: I understand many languages\n\n"
                    reply += "Try asking: 'Tell me about Gir cattle' or 'What's the milk yield of Sahiwal?'"
            else:
                if is_hindi_query:
                    reply = "मैं पशु नस्लों और खेती में मदद के लिए यहां हूं! मैं कर सकता हूं:\n\n"
                    reply += "• फोटो से नस्लों की पहचान\n"
                    reply += "• विस्तृत नस्ल जानकारी प्रदान करना\n"
                    reply += "• खेती और प्रबंधन सवालों के जवाब\n"
                    reply += "• नस्ल चयन में मदद\n\n"
                    reply += "'गिर', 'साहिवाल', या 'होल्स्टीन फ्रीजियन' जैसी विशिष्ट नस्लों के बारे में पूछें, या तुरंत पहचान के लिए फोटो अपलोड करें!"
                else:
                    reply = "I'm here to help with cattle breeds and farming! I can:\n\n"
                    reply += "• Identify breeds from photos\n"
                    reply += "• Provide detailed breed information\n"
                    reply += "• Answer farming and management questions\n"
                    reply += "• Help with breed selection\n\n"
                    reply += "Ask me about specific breeds like 'Gir', 'Sahiwal', or 'Holstein Friesian', or upload a photo for instant identification!"
        
        return jsonify({"success": True, "reply": reply})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# =============================================================================
# 5b. AUTHENTICATION JSON API (for SPA)
# =============================================================================
@app.route("/api/register", methods=['POST'])
def api_register():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    password = (data.get('password') or '').strip()
    name = (data.get('name') or '').strip()
    phone = (data.get('phone') or '').strip()
    if not email or not password or not name:
        return jsonify({"success": False, "error": "name, email and password are required"}), 400
    if len(password) < 6:
        return jsonify({"success": False, "error": "password must be at least 6 characters"}), 400
    try:
        if users_collection.find_one({'username': email}):
            return jsonify({"success": False, "error": "User with this email already exists"}), 409
        hashed_password = generate_password_hash(password)
        user_doc = {
            'username': email,
            'password_hash': hashed_password,
            'created_at': datetime.utcnow(),
            'email': email,
            'full_name': name,
            'phone': phone
        }
        result = users_collection.insert_one(user_doc)
        session['user_id'] = str(result.inserted_id)
        session['username'] = email
        user_resp = {
            "id": str(result.inserted_id),
            "email": email,
            "name": name,
            "phone": phone,
            "createdAt": user_doc['created_at'].isoformat() + 'Z'
        }
        return jsonify({"success": True, "user": user_resp}), 201
    except DuplicateKeyError:
        return jsonify({"success": False, "error": "User with this email already exists"}), 409
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/login", methods=['POST'])
def api_login():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    password = (data.get('password') or '').strip()
    if not email or not password:
        return jsonify({"success": False, "error": "email and password are required"}), 400
    user = users_collection.find_one({'username': email})
    if not user or not check_password_hash(user.get('password_hash', ''), password):
        return jsonify({"success": False, "error": "Invalid email or password"}), 401
    session['user_id'] = str(user['_id'])
    session['username'] = user['username']
    user_resp = {
        "id": str(user['_id']),
        "email": user.get('email', email),
        "name": user.get('full_name', ''),
        "phone": user.get('phone', ''),
        "createdAt": user.get('created_at').isoformat() + 'Z' if user.get('created_at') else None
    }
    return jsonify({"success": True, "user": user_resp})

@app.route("/api/me", methods=['GET'])
def api_me():
    uid = session.get('user_id')
    if not uid:
        return jsonify({"authenticated": False}), 200
    user = users_collection.find_one({'_id': ObjectId(uid)})
    if not user:
        session.clear()
        return jsonify({"authenticated": False}), 200
    user_resp = {
        "id": str(user['_id']),
        "email": user.get('email', user.get('username', '')),
        "name": user.get('full_name', ''),
        "phone": user.get('phone', ''),
        "createdAt": user.get('created_at').isoformat() + 'Z' if user.get('created_at') else None
    }
    return jsonify({"authenticated": True, "user": user_resp})

@app.route("/api/logout", methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({"success": True})

# =============================================================================
# 6. MAIN EXECUTION
# =============================================================================
if __name__ == "__main__":
    app.run(debug=True)
