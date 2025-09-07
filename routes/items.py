from flask import Blueprint, request, jsonify
from models import db, Item

items_bp = Blueprint("items", __name__)

@items_bp.route("/", methods=["GET"])
def list_items():
    items = Item.query.all()
    return jsonify([{
        "id": i.id,
        "name": i.name,
        "category": i.category,
        "price": i.price,
        "description": i.description,
        "image_url": i.image_url
    } for i in items])
