from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50))
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(300))  # new
    image_url = db.Column(db.String(300))    # new

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'))
    quantity = db.Column(db.Integer, default=1)

def init_db():
    db.create_all()

    # --- Users ---
    if not User.query.filter_by(email="admin@shop.com").first():
        admin = User(email="admin@shop.com", is_admin=True)
        admin.set_password("Admin@123")
        db.session.add(admin)

    if not User.query.filter_by(email="demo@shop.com").first():
        demo = User(email="demo@shop.com")
        demo.set_password("Demo@123")
        db.session.add(demo)

    db.session.commit()  # commit users first

    # --- Items ---
    default_items = [
        {
            "name": "Laptop",
            "category": "Electronics",
            "price": 700,
            "description": "High performance laptop",
            "image_url": "laptop.jpg"
        },
        {
            "name": "Phone",
            "category": "Electronics",
            "price": 300,
            "description": "Latest smartphone",
            "image_url": "phone.jpg"
        },
        {
            "name": "Shoes",
            "category": "Fashion",
            "price": 50,
            "description": "Comfortable shoes",
            "image_url": "shoes.jpg"
        },
        {
            "name": "Watch",
            "category": "Fashion",
            "price": 120,
            "description": "Stylish wristwatch",
            "image_url": "watch.jpg"
        }
    ]

    for item_data in default_items:
        # Check if item exists
        item = Item.query.filter_by(name=item_data["name"]).first()
        if item:
            # Update existing item
            item.description = item_data["description"]
            item.image_url = item_data["image_url"]
            item.category = item_data["category"]
            item.price = item_data["price"]
        else:
            # Create new item
            new_item = Item(
                name=item_data["name"],
                category=item_data["category"],
                price=item_data["price"],
                description=item_data["description"],
                image_url=item_data["image_url"]
            )
            db.session.add(new_item)

    db.session.commit()
