from flask import Blueprint, request, jsonify, g
import sqlite3
from app.db import get_db
from app.models import get_all_recipes
from app.auth_helpers import require_token
from app.recipe_helpers import recipe_to_dict

recipes_bp = Blueprint("recipes", __name__, url_prefix="/recipes")

@recipes_bp.get("/mine")
@require_token
def list_mine():
    user_id = g.user_id
    db = get_db()
    rows = db.execute(
        "SELECT * FROM recipes WHERE owner_id = ?", (user_id,)
    ).fetchall()
    return jsonify([recipe_to_dict(row) for row in rows])


@recipes_bp.get("")
def list_recipes():
    recipes = get_all_recipes()
    return jsonify(recipes)


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


@recipes_bp.post("")
@require_token
def create_recipe():
    user_id = g.user_id  # Get the authenticated user's ID from the token

    # your existing recipe creation logic here
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                user_id  # Set the owner_id to the authenticated user's ID
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


@recipes_bp.patch("/<int:recipe_id>")
@require_token
def update_recipe(recipe_id):
    db = get_db()

    # 🔒 1) Load the recipe and enforce ownership
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    
    if recipe["owner_id"] != g.user_id and g.role != "admin":
        return jsonify({"error": "forbidden: you do not own this recipe"}), 403

    # ✅ 2) Existing update logic (only runs if user is the owner)
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400
    
    values.append(recipe_id)

    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?",
            values,
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    # At this point, recipe definitely exists & is owned by user, so no need for 404 check on rowcount
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()
    return jsonify(recipe_to_dict(row))


@recipes_bp.delete("/<int:recipe_id>")
@require_token
def delete_recipe(recipe_id):
    user_id = g.user_id
    role = g.role

    db = get_db()
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if recipe["owner_id"] != user_id and role != "admin":
        return jsonify({"error": "forbidden: you do not own this recipe"}), 403

    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    return "", 204