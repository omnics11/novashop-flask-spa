from flask import Blueprint, request, jsonify
from models import db, CartItem, Item, User
import jwt
from flask import current_app as app

cart_bp = Blueprint("cart", __name__)

# Helper: get user from JWT token
def get_user_from_token():
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        token = auth.split(" ")[1]
        try:
            payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            user_id = payload.get("user_id")
            if not user_id:
                return None
            user = User.query.get(user_id)
            return user
        except jwt.ExpiredSignatureError:
            print("JWT expired")
            return None
        except jwt.InvalidTokenError:
            print("JWT invalid")
            return None
    return None

# Get current cart
@cart_bp.route("/", methods=["GET"])
def get_cart():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    items = CartItem.query.filter_by(user_id=user.id).all()
    result = []
    for c in items:
        i = Item.query.get(c.item_id)
        if i:
            result.append({
                "item_id": i.id,
                "name": i.name,
                "price": i.price,
                "quantity": c.quantity
            })
    return jsonify(result)

# Add or increase item in cart
@cart_bp.route("/", methods=["POST"])
def add_to_cart():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    item_id = data.get("item_id")
    quantity = data.get("quantity", 1)

    cart_item = CartItem.query.filter_by(user_id=user.id, item_id=item_id).first()
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(user_id=user.id, item_id=item_id, quantity=quantity)
        db.session.add(cart_item)

    db.session.commit()
    return jsonify({"message": "Item added to cart"})

# Decrease quantity
@cart_bp.route("/decrease", methods=["POST"])
def decrease_quantity():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    item_id = data.get("item_id")
    cart_item = CartItem.query.filter_by(user_id=user.id, item_id=item_id).first()
    if cart_item:
        cart_item.quantity -= 1
        if cart_item.quantity <= 0:
            db.session.delete(cart_item)
        db.session.commit()

    return jsonify({"message": "Quantity updated"})

# Remove item completely
@cart_bp.route("/remove", methods=["POST"])
def remove_from_cart():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    item_id = data.get("item_id")
    cart_item = CartItem.query.filter_by(user_id=user.id, item_id=item_id).first()
    if cart_item:
        db.session.delete(cart_item)
        db.session.commit()

    return jsonify({"message": "Item removed"})
