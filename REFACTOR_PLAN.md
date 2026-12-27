

# 1. Distinct responsibilities (current app.py)
- Counting rule: Count each feature area and architectural layer as one responsibility. Group related functions that serve the same purpose.
- List:
  1. Auth routes — handle registration and login requests.
  2. Auth logic — hash passwords, verify credentials, and issue signed JWTs.
  3. Auth data access — execute user-related database queries.
  4. Recipe routes — handle recipe CRUD requests.
  5. Recipe data access — execute recipe-related database queries.
  6. Security middleware — verify JWTs and enforce ownership and role-based permissions.
  7. Database management — initialize, open, and close database connections.
  8. Configuration — manage environment variables and secrets.
  9. Application startup — initialize and run Flask.
- Total: 9 responsibilities (based on the currently described app; verify against source).


# 2. Target layout
app/
  __init__.py
  auth/
    __init__.py
    routes.py
    service.py
    repository.py
  recipes/
    __init__.py
    routes.py
    service.py
    repository.py
  middleware/
    __init__.py
    authentication.py
    authorization.py
  db.py
  config.py

tests/
  test_auth.py
  test_recipes.py
  test_security.py

run.py
.env
.gitignore
requirements.txt
REFACTOR_PLAN.md
README.md

- Routes: Handle HTTP requests, responses, and status codes.
- Services: Implement business logic and resource-level permissions.
- Repositories: Execute parameterized database queries.
- Middleware: Reuse JWT validation and applicable permission checks.
- Shared modules: Manage configuration, database connections, Flask initialization, and startup.
- Tests: Verify the public contract and security behavior before and after refactoring.
Keep .env and real secrets out of version control. Preserve public URLs when registering route blueprints; do not add new URL prefixes just because modules move.


# 3. Acceptance list (public contract)
Baseline note: This list uses the six endpoints supplied for this plan and behavior discussed in the course. 
Items marked Verify baseline must be confirmed using the existing app before moving code. Keep its existing 
field names, response bodies, status codes, and access rules unchanged.

POST /register
- Request: JSON containing username and password; include email if required by the current registration schema.
- Expected: 201 Created. Creates a user, stores a password hash rather than plaintext, and returns existing public user information without the password or hash.
- Errors: 400 Bad Request for missing or invalid required data; 409 Conflict when the username already exists.
- Verify baseline: Whether email is required or unique, the exact response fields, and all current validation errors.

POST /login
- Request: JSON containing the existing login identifier (email or username) and password.
- Expected: 200 OK with a signed JWT after credentials pass password-hash verification. The token contains the authenticated user identity (sub), never the password.
- Errors: 401 Unauthorized for incorrect credentials or an unknown user; preserve the current generic error response.
- Verify baseline: Exact login identifier, token response field, token claims, and status for missing or malformed input (e.g., 400 if currently implemented).

PATCH /recipes/<recipe_id>
- Request: Recipe ID in the URL, JSON containing the recipe fields to update, and Authorization: Bearer <token>.
- Expected: 200 OK for the owner (or an admin if permitted by the existing role policy). Updates only allowed fields and preserves the existing response format.
- Errors: 401 Unauthorized for a missing, invalid, or expired JWT; 403 Forbidden for an authenticated ordinary user who does not own the recipe. No unauthorized update occurs.
- Verify baseline: Allowed fields, exact response body, validation errors, missing-recipe behavior (typically 404), and admin behavior.

DELETE /recipes/<recipe_id>
- Request: Recipe ID in the URL and Authorization: Bearer <token>.
- Expected: 204 No Content when an authorized owner or permitted admin successfully deletes the recipe. The response body is empty.
- Errors: 401 Unauthorized for a missing, invalid, or expired JWT; 403 Forbidden for an authenticated non-owner without admin permission. The recipe remains unchanged when access is denied.

GET /recipes
- Request: GET request to /recipes, with the existing query parameters and authentication header if required by the current endpoint.
- Expected: 200 OK. Returns the existing recipe collection in its current JSON format, respecting its current visibility and ownership rules.
- Errors: If protected, 401 Unauthorized for a missing, invalid, or expired JWT. Preserve any existing query validation errors.

POST /recipes
- Request: JSON containing the existing required recipe fields and Authorization: Bearer <token> for the protected creation route.
- Expected: 201 Created on successful creation (confirm current status and response). The owner is assigned using the authenticated identity from verified JWT claims, not a client-supplied user ID.
- Errors: 401 Unauthorized for a missing, invalid, or expired JWT; 400 Bad Request for invalid or missing recipe data if that is the existing validation behavior.
- Verify baseline: Required fields, exact success status and response body, validation rules, and handling of a supplied owner_id.