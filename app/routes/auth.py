import sqlite3
from flask import Blueprint, request, jsonify, current_app, g

from app.services.auth_service import hash_password, verify_password, create_token

auth_bp = Blueprint("auth", __name__)

# you’ll need access to get_db from somewhere:
from app.db import get_db  # if you expose it there, or we’ll adjust



@auth_bp.post("/register")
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

    password_hash = hash_password(password)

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


@auth_bp.post("/login")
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

    if row is None or not verify_password(row["password_hash"], password):
        return jsonify({"error": "Invalid username or password"}), 401

    token = create_token(
        user_id=row["id"],
        username=row["username"],
        role=row["role"],
        jwt_secret=current_app.config["JWT_SECRET"]
    )

    return jsonify({
        "id": row["id"],
        "username": row["username"],
        "email": row["email"],
        "role": row["role"],
        "token": token
    }), 200