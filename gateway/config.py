import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    SECRET_KEY = os.getenv("JWT_SECRET", "dev-jwt-secret")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-jwt-secret")
    INTERNAL_SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-token")
    USERS_SERVICE_URL = os.getenv("USERS_SERVICE_URL", "http://127.0.0.1:5001").rstrip("/")
    RECIPES_SERVICE_URL = os.getenv("RECIPES_SERVICE_URL", "http://127.0.0.1:5002").rstrip("/")
    SLOW_SERVICE_BASE_URL = os.getenv("SLOW_SERVICE_BASE_URL", "http://127.0.0.1:5001").rstrip("/")
    USERS_TIMEOUT_SECONDS = 0.20
    RECIPES_TIMEOUT_SECONDS = 0.40
    SLOW_BATCH_TIMEOUT_SECONDS = 1.50
