"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3 
import os
from .config import Config, DevelopmentConfig, TestingConfig, ProductionConfig
from dotenv import load_dotenv
import jwt
from datetime import datetime, timedelta, timezone
from flask import Flask, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
from flask import g



def create_app(config_name="default"):   
    load_dotenv()
    app = Flask(__name__)

    jwt_secret = os.getenv("JWT_SECRET")

    if not jwt_secret or not jwt_secret.strip():
        raise RuntimeError("JWT_SECRET is required but missing or empty")
    
    app.config["JWT_SECRET"] = jwt_secret

    if config_name == "development":
        app.config.from_object(DevelopmentConfig)
    elif config_name == "testing":
        app.config.from_object(TestingConfig)
    elif config_name == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(Config)

    app.config["CONFIG_NAME"] = config_name  # The settings now belong to each application instance rather than being global variables.
    app.config["JWT_SECRET"] = os.getenv("JWT_SECRET")

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(database=app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db


    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def require_token(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return jsonify({"error": "missing or invalid Authorization header"}), 401

            token = auth_header.split(" ", 1)[1]

            try:
                claims = jwt.decode(token, app.config["JWT_SECRET"], algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "token expired, please log in again"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "invalid token"}), 401

            # Normalize identity and role once
            g.user_id = int(claims.get("sub")) # authenticated identity available
            g.role = claims.get("role", "user") # default to 'user' if role claim is missing

            return fn(*args, **kwargs)
        return wrapper

    def recipe_to_dict(row):
        return {
            "id": row["id"],
            "title": row["title"],
            "ingredients": row["ingredients"],
            "instructions": row["instructions"],
            "is_public": bool(row["is_public"]),
        }


    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    @app.get("/recipes")
    def list_recipes():
        rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
        return jsonify([recipe_to_dict(r) for r in rows])

    @app.get("/recipes/<int:recipe_id>")
    def get_recipe(recipe_id):
        row = get_db().execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        return jsonify(recipe_to_dict(row))


    @app.post("/recipes")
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



    @app.patch("/recipes/<int:recipe_id>")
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


    @app.delete("/recipes/<int:recipe_id>")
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


    @app.post("/login")
    def login():
        data = request.get_json(silent=True)

        # Basic input validation
        if not data:
            return jsonify({"error": "JSON body is required"}), 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400

        db = get_db()

        row = db.execute(
            "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if row is None or not check_password_hash(row["password_hash"], password):
            return jsonify({"error": "Invalid username or password"}), 401

        payload = {
            "sub": str(row["id"]),          # user id as string
            "username": row["username"],
            "role": row["role"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=1)  # token expires in 1 hour
        }

        token = jwt.encode(payload, app.config["JWT_SECRET"], algorithm="HS256")

        return jsonify({
            "id": row["id"],
            "username": row["username"],
            "email": row["email"],
            "role": row["role"],
            "token": token
        }), 200


    @app.post("/register")
    def register():
        data = request.get_json(silent=True)

        # Basic input validation
        if not data:
            return jsonify({"error": "JSON body is required"}), 400

        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        if not username or not email or not password:
            return (
                jsonify({"error": "username, email, and password are required"}),
                400,
            )

        db = get_db()

        password_hash = generate_password_hash(password)

        try:
            cur = db.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (username, email, password_hash),
            )
            db.commit()
        except sqlite3.IntegrityError:
            # username or email violated UNIQUE constraint
            return jsonify({"error": "username or email already in use"}), 409

        # Fetch the new user to return safe fields
        row = db.execute("SELECT id, username, email FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()

        return (
            jsonify(
                {
                    "id": row["id"],
                    "username": row["username"],
                    "email": row["email"],
                }
            ),
            201,
        )

    
    return app



