"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import os
from .config import Config, DevelopmentConfig, TestingConfig, ProductionConfig
from dotenv import load_dotenv
from app.db import init_db
from flask import Flask, app, g, jsonify
from flask import g
from app.routes.auth import auth_bp 
from app.routes.recipes import recipes_bp
from app.extensions import db



def create_app(config_name="default"):   
    load_dotenv()
    app = Flask(__name__)

    jwt_secret = os.getenv("JWT_SECRET")

    if not jwt_secret or not jwt_secret.strip():
        raise RuntimeError("JWT_SECRET is required but missing or empty")
    
    app.config["JWT_SECRET"] = jwt_secret

    if config_name == "development":
        app.config.from_object(DevelopmentConfig)
    elif config_name == "testing":
        app.config.from_object(TestingConfig)
    elif config_name == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(Config)

    app.config["CONFIG_NAME"] = config_name  # The settings now belong to each application instance rather than being global variables.
    app.config["JWT_SECRET"] = os.getenv("JWT_SECRET")

    # Build an absolute path to instance/recipes.db
    db_path = os.path.join(app.instance_path, "recipes.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)                     # Attach SQLAlchemy ORM to this app
    init_db(app.config["DATABASE"])      # Initialize existing SQLite schema

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()


    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})
    
    return app



