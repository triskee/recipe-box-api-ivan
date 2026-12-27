class Config:
    DEBUG = False
    DATABASE = "recipes.db"  # default / production-style value

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes-dev.db"

class TestingConfig(Config):
    DEBUG = False
    DATABASE = "recipes-test.db"

class ProductionConfig(Config):
    # inherits DEBUG = False from Config
    DATABASE = "recipes.db"