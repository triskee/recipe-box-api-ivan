# Curl commands

# Create recipes
curl -i -X POST http://localhost:5000/recipes \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwidXNlcm5hbWUiOiJhbGljZSIsInJvbGUiOiJ1c2VyIiwiZXhwIjoxNzk3MTkxNDM2fQ.jltYZdFmjKrbhjk5QoRXD8DUdG5ApfzUoVJSRh9pna8" \
  -H "Content-Type: application/json" \
  -d '{"title": "Roby salad", "ingredients": "Romaine Lettuce, bellpeppers, orange, and cilantro dressing"}'

# PATCH/UPDATE
curl -i -X PATCH http://localhost:5000/recipes/1 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIyIiwidXNlcm5hbWUiOiJpdmFuIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzk3MTkyMDc5fQ.igOh7NPVFrAW7b6-FgqiNqK9V6yfyLghoN8SWWiPPYw" \
  -H "Content-Type: application/json" \
  -d '{"instructions": "boil water for about 30 minutes"}'  

eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwidXNlcm5hbWUiOiJhbGljZSIsInJvbGUiOiJ1c2VyIiwiZXhwIjoxNzk3MTkxNDM2fQ.jltYZdFmjKrbhjk5QoRXD8DUdG5ApfzUoVJSRh9pna8

# login
curl -i \ -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "ivan",
    "password": "test1234"
  }'

# Register user
curl -i -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "username": "alice",
    "password": "test1234"
  }'

  curl -i -X PATCH http://localhost:5000/recipes/7 \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Yummy, Creamy Chilli", "ingredients": "water,vinegar,beans,bacon, beef"}'


# DELETE
curl -i -X DELETE http://localhost:5000/recipes/2 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIyIiwidXNlcm5hbWUiOiJpdmFuIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzk3MTkyMDc5fQ.igOh7NPVFrAW7b6-FgqiNqK9V6yfyLghoN8SWWiPPYw"

In SQLite, promote a third user to admin, or turn one of these into admin:

sqlite3 recipes.db
SELECT id, username, role FROM users;
UPDATE users SET role = 'admin' WHERE username = 'adminuser';  -- or 'bob' if you prefer
SELECT id, username, role FROM users;  