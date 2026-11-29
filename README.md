# Recipe Box API

A small, working Flask + SQLite API for keeping recipes. Full CRUD, clean
status codes - and **no authentication at all**. Anyone who can reach it can
read, change, or delete anything. In BE104 you fix that: real users, hashed
passwords, JSON Web Tokens, ownership rules, and middleware.

## Run it

```
python init_db.py
python app.py
```

Requires Python 3.10+ and Flask (`pip install -r requirements.txt`).

## Try it

```
curl http://127.0.0.1:5000/recipes
curl http://127.0.0.1:5000/recipes/1
curl -X POST http://127.0.0.1:5000/recipes -H "Content-Type: application/json" \
     -d '{"title": "Toast", "ingredients": "bread"}'
curl -X DELETE http://127.0.0.1:5000/recipes/1
```

## Endpoints

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | /recipes | 200 | |
| GET | /recipes/&lt;id&gt; | 200 | 404 |
| POST | /recipes | 201 | 400 bad body · 409 duplicate title |
| PATCH | /recipes/&lt;id&gt; | 200 | 400 · 404 · 409 |
| DELETE | /recipes/&lt;id&gt; | 204 | 404 |

`is_public` is stored on every recipe but nothing enforces it yet - by the end
of Unit 3, private recipes will only be visible to their owners.


## cloning
We’ll do four things, end to end:


Clone the recipe-box-api skeleton to your machine
Run it and hit a couple of endpoints to prove it works
Make a tiny tracked change (like a README note) and commit it
Point origin at your own empty GitHub repo and push
To start, I want to see this first step from your machine:


In whatever parent folder you want to keep this project in, run:

git clone https://github.com/Maestro-College-AI-Software-Engineering/recipe-box-api
cd recipe-box-api
git log --oneline -5
git remote -v

Paste the full terminal output of those commands here (you can copy from your terminal and drop it in).


Next step: get the API running locally so we know the project actually works.


In the recipe-box-api folder, run these commands in order:

Bash
python -m venv venv
source venv/bin/activate   # on macOS
pip install -r requirements.txt
python init_db.py
python app.py