"""
=========================================
MAIN FLASK APPLICATION (ENTRY POINT)
=========================================

Purpose:
- Initialize Flask application
- Register all feature modules (Blueprints)
- Start the development server

This is the main starting file of the project.
"""

from flask import Flask
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

print("Gemini API Key:", GEMINI_API_KEY)

# ================= FLASK APP INITIALIZATION =================
app = Flask(__name__)

# Secret key is used for:
# - Securing user sessions
# - Encrypting cookies
# - Authentication system (login/session handling)
app.secret_key = "secret123"


# ================= IMPORT BLUEPRINTS (MODULAR ROUTES) =================
# Each blueprint represents a separate module of the system:
# - auth: login / signup
# - chat: chatbot system
# - admin: admin panel

from auth import auth_bp
from chat import chat_bp
from admin import admin_bp


# ================= REGISTER BLUEPRINTS =================
# This connects all modular routes with the main Flask app

app.register_blueprint(auth_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(admin_bp)


# ================= RUN THE APPLICATION =================
if __name__ == "__main__":
    # debug=True enables:
    # - automatic server reload on code changes
    # - detailed error messages for development
    app.run(debug=True)