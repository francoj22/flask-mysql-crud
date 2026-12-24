import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from marshmallow import Schema, fields, ValidationError

app = Flask(__name__)

# Uses 'mysql' hostname matching the service name in docker-compose.yml
db_user = os.getenv("MYSQL_USER", "root")
db_pass = os.getenv("MYSQL_PASSWORD", "rootpass")
db_host = os.getenv("MYSQL_HOST", "mysql")
db_name = os.getenv("MYSQL_DATABASE", "studentdb")

app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:3306/{db_name}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --- SQLAlchemy Model ---
class Item(db.Model):
    __tablename__ = "items"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(50), nullable=False, default="available")

# --- Marshmallow Schema ---
class ItemSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    description = fields.Str(load_default=None)
    status = fields.Str(load_default="available")

item_schema = ItemSchema()
items_schema = ItemSchema(many=True)

# Create tables on startup
with app.app_context():
    db.create_all()

# --- CRUD Routes ---

# CREATE
@app.route("/items", methods=["POST"])
def create_item():
    json_data = request.get_json()
    if not json_data:
        return jsonify({"message": "No input data provided"}), 400
    try:
        data = item_schema.load(json_data)
    except ValidationError as err:
        return jsonify(err.messages), 422

    new_item = Item(name=data["name"], description=data["description"])
    db.session.add(new_item)
    db.session.commit()
    return jsonify(item_schema.dump(new_item)), 201

# READ ALL
@app.route("/items", methods=["GET"])
def get_items():
    all_items = db.session.scalars(db.select(Item)).all()
    return jsonify(items_schema.dump(all_items)), 200

# READ ONE
@app.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = db.session.get(Item, item_id)
    if not item:
        return jsonify({"message": "Item not found"}), 404
    return jsonify(item_schema.dump(item)), 200

# UPDATE (Partial or Full)
@app.route("/items/<int:item_id>", methods=["PUT", "PATCH"])
def update_item(item_id):
    item = db.session.get(Item, item_id)
    if not item:
        return jsonify({"message": "Item not found"}), 404

    json_data = request.get_json()
    if not json_data:
        return jsonify({"message": "No input data provided"}), 400

    try:
        # partial=True allows updating only a subset of fields
        data = item_schema.load(json_data, partial=(request.method == "PATCH"))
    except ValidationError as err:
        return jsonify(err.messages), 422

    if "name" in data:
        item.name = data["name"]
    if "description" in data:
        item.description = data["description"]

    db.session.commit()
    return jsonify(item_schema.dump(item)), 200

# DELETE
@app.route("/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    item = db.session.get(Item, item_id)
    if not item:
        return jsonify({"message": "Item not found"}), 404

    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Item deleted"}), 200


@app.route("/items/exists/<string:name>", methods=["GET"])
def check_item_exists(name):
    stmt = db.select(Item).where(Item.name == name)
    found_item = db.session.scalar(stmt)
    if not found_item:
        return jsonify({"exists": False, "message": f"Item '{name}' not found"}), 404
    return jsonify({"exists": True, "item": item_schema.dump(found_item)}), 200

@app.route("/items/mark-sold", methods=["PATCH"])
def mark_items_sold():
    json_data = request.get_json()
    if not json_data or "names" not in json_data or not isinstance(json_data["names"], list):
        return jsonify({"message": "Provide a JSON object with a 'names' list"}), 400

    names_list = json_data["names"]

    # 1. Find all matching items in one query
    stmt = db.select(Item).where(Item.name.in_(names_list))
    found_items = db.session.scalars(stmt).all()

    # 2. Update status to 'sold'
    for item in found_items:
        item.status = "sold"

    db.session.commit()

    # 3. Track which requested names were found vs. missing
    found_names = {item.name for item in found_items}
    not_found = [name for name in names_list if name not in found_names]

    return jsonify({
        "updated_count": len(found_items),
        "updated_items": items_schema.dump(found_items),
        "not_found": not_found
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)