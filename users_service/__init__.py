from flask import Flask
from users_service.config import Config
from users_service.extensions import db, limiter, migrate
from users_service.routes import users_bp
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    from users_service import models
    migrate.init_app(app, db, directory="users_service/migrations")
    limiter.init_app(app)
    app.register_blueprint(users_bp)
    return app
