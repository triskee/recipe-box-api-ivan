

import app
from app.db import get_connection
from flask import current_app
from app.extensions import db


def get_all_recipes():
    connection = get_connection(current_app.config["DATABASE"])
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM recipes ORDER BY id")
    recipes = cursor.fetchall()
    connection.close()
    return [dict(recipe) for recipe in recipes] 


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(80), nullable=False, default="user")


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.Text, nullable=False, unique=True)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    owner_id = db.Column(db.Integer, nullable=False)