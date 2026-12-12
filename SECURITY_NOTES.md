
# Security baseline – 2026-12-03

- Anonymous `GET /recipes` returns all recipes, including private ones such as `"Secret family hot sauce"` where `is_public: false`.
- Anonymous `PATCH /recipes/3` successfully changes the title of a private recipe. Response: `200 OK`, confirmed by a follow-up `GET` showing the new title.
- Anonymous `DELETE /recipes/1` returns `204 No Content`, allowing deletion of an existing recipe without any authentication.


# test credentials


