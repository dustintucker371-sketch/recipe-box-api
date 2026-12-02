from flask import Flask
from recipes_service.config import Config
from recipes_service.extensions import cache, db, migrate
from recipes_service.routes import recipes_bp
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    from recipes_service import models
    migrate.init_app(app, db, directory="recipes_service/migrations")
    cache.init_app(app)
    app.register_blueprint(recipes_bp)
    return app
