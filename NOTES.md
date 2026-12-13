Token decoded fine → user id 2, username "ivan", role: "admin".

Recipe 1 is still owned by alice (not user 2).

Your check:

if recipe["owner_id"] != user_id and role != "admin":
    return jsonify({"error": "forbidden: you do not own this recipe"}), 403
Here:

recipe["owner_id"] != user_id is true (admin doesn’t own it)
role != "admin" is false
So True and False → False, the if block does not run, and the admin is allowed through ✅



Right now the API already:

Logs users in
Issues a JWT
Uses that token to verify who is asking before allowing recipe edits/deletes
Enforces ownership on recipes


We have two options:

<Quick and destructive: drop recipes.db, let your app recreate it from the updated SCHEMA (you lose all users/recipes).

Here’s the pattern:


Stop your server (if it’s running).

From the root of recipe-box-api, delete the DB file:

rm recipes.db
Make sure your SCHEMA string is updated to:

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);
Start your server again.
Your app should recreate recipes.db and run the full SCHEMA, so now users includes role with default 'user'

<Non-destructive: run an ALTER TABLE to add the role column to the existing users table.

Since already have data, I will 

Open a SQLite shell on recipes.db, for example:

-sqlite3 recipes.db
-In the SQLite prompt, run:

   ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user';

-check

PRAGMA table_info(users);


# What I accomplished in this lesson:

1. Added roles to your user model


Updated users table to include:

role TEXT NOT NULL DEFAULT 'user'
So every user now has a clear label: "user" or "admin".

2. Carried roles in the JWT


Login now does:

row = db.execute(
    "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
    (username,),
).fetchone()

payload = {
    "sub": str(row["id"]),
    "username": row["username"],
    "role": row["role"],
    "exp": ...
}
Tokens now say who the user is and what role they have.

3. Role-aware authorization on recipes


In both PATCH and DELETE routes you now:


Verify token (auth) → 401 on bad/missing tokens.

Load recipe → 404 if not found.

Check ownership or admin:

if recipe["owner_id"] != user_id and role != "admin":
    return jsonify({"error": "forbidden: you do not own this recipe"}), 403

This gives you:


Owner, role user → allowed
Non-owner, role user → 403 Forbidden
Admin, role admin → allowed even without ownership
Missing/invalid token → 401 Unauthorized

***************************************************************
********* Consolidating checks into middleware ***********

Centralized token extraction + JWT validation in require_token
Normalized identity/role once into g.user_id / g.role
Kept ownership/admin checks in the routes
Removed the duplicated auth blocks from POST, PATCH, DELETE