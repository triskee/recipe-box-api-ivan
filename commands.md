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
    "username": "ivan3",
    "password": "UNKNOWN"
  }'

# Register user
curl -i -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "bob@example.com",
    "username": "bob",
    "password": "UNKNOWN"
  }'

  curl -i -X PATCH http://localhost:5000/recipes/7 \
  -H "Authorization: Bearer UNKNOWN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Yummy, Creamy Chilli", "ingredients": "water,vinegar,beans,bacon, beef"}'


# DELETE
curl -i -X DELETE http://localhost:5000/recipes/7 \
  -H "Authorization: Bearer UNKNOWN"