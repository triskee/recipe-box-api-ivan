import jwt
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(password):
    """Generate and return a secure password hash."""
    return generate_password_hash(password)


def verify_password(password_hash, password):
    """Verify whether a password matches its stored hash."""
    return check_password_hash(password_hash, password)


def create_token(user_id, username, role, jwt_secret):
    """Create and return a signed JWT for an authenticated user."""
    payload = {
        "sub": str(user_id),
        "username": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }

    return jwt.encode(payload, jwt_secret, algorithm="HS256")