
import os


class Config:
    DEBUG = False
    TESTING = False
    DATABASE = os.getenv("DATABASE", "recipes.db")


class DevelopmentConfig(Config):
    DEBUG = os.getenv("DEV_DEBUG", "true").lower() == "true"
    DATABASE = os.getenv("DEV_DATABASE", "recipes-dev.db")


class TestingConfig(Config):
    TESTING = True
    DATABASE = os.getenv("TEST_DATABASE", "recipes-test.db")


class ProductionConfig(Config):
    DATABASE = os.getenv("PROD_DATABASE", "recipes.db")