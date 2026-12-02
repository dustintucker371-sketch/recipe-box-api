import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    SECRET_KEY = os.getenv("JWT_SECRET", "dev-jwt-secret")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-jwt-secret")
    INTERNAL_SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-token")
    SQLALCHEMY_DATABASE_URI = os.getenv("USERS_DATABASE_URL", "sqlite:///users.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    RATELIMIT_STORAGE_URI = "memory://"
