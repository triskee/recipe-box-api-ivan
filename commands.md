# Curl commands

# Create recipes
curl -i -X POST http://localhost:5000/recipes \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Ensalada Robys", "ingredients": "Pollo desebrado, Romaine lettuce, cilantro dressing with"}'

# PATCH/UPDATE
curl -i -X PATCH http://localhost:5000/recipes/1 \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Ensalada Robys y mas", "ingredients": "Pollo desebrado, Romaine lettuce, cilantro dressing with olive oil"}'  



# login
curl -i \ -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "Adriana1234",
    "password": "test1234"
  }'

# Register user
curl -i -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "adriana1234@example.com",
    "username": "Adriana1234",
    "password": "test1234"
  }'


# DELETE
curl -i -X DELETE http://localhost:5000/recipes/2 \
  -H "Authorization: Bearer UNKNOWN"


# GET
curl -s http://127.0.0.1:5000/recipes \
  -H "Authorization: Bearer $TOKEN"




In SQLite, promote a third user to admin, or turn one of these into admin:

sqlite3 recipes.db
SELECT id, username, role FROM users;
UPDATE users SET role = 'admin' WHERE username = 'adminuser';  -- or 'bob' if you prefer
SELECT id, username, role FROM users;  

