import jwt
from functools import wraps
from flask import request, jsonify, g, current_app


def require_token(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid Authorization header"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            claims = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid token"}), 401

        # Normalize identity and role once
        g.user_id = int(claims.get("sub")) # authenticated identity available
        g.role = claims.get("role", "user") # default to 'user' if role claim is missing

        return fn(*args, **kwargs)
    return wrapper