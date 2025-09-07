import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from models import db, init_db, User
from routes.auth import auth_bp
from routes.items import items_bp
from routes.cart import cart_bp
import werkzeug.security as ws

# Load environment variables from .env
load_dotenv()

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecom.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SECRET_KEY"] = os.getenv("JWT_SECRET", "fallbacksecret")  # fallback if .env missing

# Initialize DB and CORS
db.init_app(app)
CORS(app)

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(items_bp, url_prefix="/api/items")
app.register_blueprint(cart_bp, url_prefix="/api/cart")

# Serve frontend
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

# Create default admin user
def create_default_admin():
    with app.app_context():
        admin = User.query.filter_by(email="admin@shop.com").first()
        if not admin:
            hashed_pw = ws.generate_password_hash("admin123")
            admin = User(email="admin", password=hashed_pw)
            db.session.add(admin)
            db.session.commit()
            print("✅ Default admin user created: admin / admin123")
        else:
            print("ℹ️ Admin already exists")
from flask import Blueprint, jsonify, current_app, url_for
from models import Item

items_bp = Blueprint("items_bp", __name__)

@items_bp.route("/", methods=["GET"])
def get_items():
    items = Item.query.all()
    result = []
    for item in items:
        # Generate full URL using url_for
        image_url = url_for('static', filename=f'images/{item.image_url}', _external=True) if item.image_url else url_for('static', filename='images/placeholder.jpg', _external=True)
        result.append({
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "price": item.price,
            "description": item.description,
            "image_url": image_url
        })
    return jsonify(result)

# Main entry point
if __name__ == "__main__":
    with app.app_context():
        init_db()                # create tables first
        create_default_admin()   # create admin user if missing
    app.run(debug=True)
