import hmac
from functools import wraps
import jwt
from flask import current_app, g, jsonify, request
def require_service_and_user(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        exp = current_app.config["INTERNAL_SERVICE_TOKEN"]
        prov = request.headers.get("X-Internal-Service-Token")
        if not prov: return jsonify({"error": "INTERNAL_AUTH_FAILED", "message": "Missing X-Internal-Service-Token"}), 401
        if not hmac.compare_digest(prov, exp): return jsonify({"error": "INTERNAL_AUTH_FAILED", "message": "Invalid X-Internal-Service-Token"}), 403
        ah = request.headers.get("Authorization", "")
        if not ah.startswith("Bearer "): return jsonify({"error": "USER_JWT_AUTH_FAILED", "message": "Missing or malformed Authorization header"}), 401
        tok = ah.split(" ", 1)[1].strip()
        try:
            p = jwt.decode(tok, current_app.config["JWT_SECRET"], algorithms=["HS256"], options={"require": ["sub", "exp", "iat"]})
            g.user_id = int(p["sub"])
            g.user_role = p.get("role", "user")
        except jwt.PyJWTError:
            return jsonify({"error": "USER_JWT_AUTH_FAILED", "message": "Invalid or expired user token"}), 401
        return fn(*args, **kwargs)
    return wrapper
