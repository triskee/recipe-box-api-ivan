# Curl commands

# Create recipes
curl -i -X POST http://localhost:5000/recipes \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Yummy, Creamy Chilli Pepper & serrano", "ingredients": "water,vinegar,beans,bacon, beef"}'

# PATCH/UPDATE
curl -i -X PATCH http://localhost:5000/recipes/7 \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Yummy, Creamy Serrano", "ingredients": "water,vinegar,beans,bacon, beef"}'  


# login
curl -i \ -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "bob",
    "password": "test1234"
  }'

# Register user
curl -i -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "ivan@example.com",
    "username": "ivan",
    "password": "test1234"
  }'

  curl -i -X PATCH http://localhost:5000/recipes/7 \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Yummy, Creamy Chilli", "ingredients": "water,vinegar,beans,bacon, beef"}'


# DELETE
curl -i -X DELETE http://localhost:5000/recipes/7 \
  -H "Authorization: Bearer UNKNOWN"



In SQLite, promote a third user to admin, or turn one of these into admin:

sqlite3 recipes.db
SELECT id, username, role FROM users;
UPDATE users SET role = 'admin' WHERE username = 'adminuser';  -- or 'bob' if you prefer
SELECT id, username, role FROM users;  