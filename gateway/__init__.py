from flask import Flask
from gateway.config import Config
from gateway.routes import gateway_bp
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.register_blueprint(gateway_bp)
    return app
