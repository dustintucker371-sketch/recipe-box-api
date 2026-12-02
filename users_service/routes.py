import asyncio, datetime, hmac
from functools import wraps
import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from users_service.extensions import db, limiter
from users_service.models import User
users_bp = Blueprint("users", __name__)
def require_internal_token(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        exp = current_app.config["INTERNAL_SERVICE_TOKEN"]
        prov = request.headers.get("X-Internal-Service-Token")
        if not prov: return jsonify({"error": "INTERNAL_AUTH_FAILED", "message": "Missing X-Internal-Service-Token"}), 401
        if not hmac.compare_digest(prov, exp): return jsonify({"error": "INTERNAL_AUTH_FAILED", "message": "Invalid X-Internal-Service-Token"}), 403
        return fn(*args, **kwargs)
    return wrapper
def require_user_jwt(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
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
@users_bp.get("/health")
def health(): return jsonify({"status": "ok", "service": "users_service"})
@users_bp.get("/slow")
async def slow():
    d = float(request.args.get("delay", 1.0))
    await asyncio.sleep(d)
    return jsonify({"status": "ok", "delay": d, "id": request.args.get("id")}), 200
@users_bp.post("/register")
@limiter.limit("10 per minute")
@require_internal_token
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    pw = data.get("password") or ""
    role = data.get("role", "user")
    if role not in ("user", "admin"): role = "user"
    if not email or not pw: return jsonify({"error": "email and password are required"}), 400
    if User.query.filter_by(email=email).first(): return jsonify({"error": "email already exists"}), 409
    u = User(email=email, password_hash=generate_password_hash(pw), role=role)
    db.session.add(u)
    db.session.commit()
    return jsonify({"id": u.id, "email": u.email, "role": u.role}), 201
@users_bp.post("/login")
@limiter.limit("10 per minute")
@require_internal_token
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    pw = data.get("password") or ""
    u = User.query.filter_by(email=email).first()
    if not u or not check_password_hash(u.password_hash, pw): return jsonify({"error": "Invalid credentials"}), 401
    now = datetime.datetime.now(datetime.timezone.utc)
    tok = jwt.encode({"sub": str(u.id), "email": u.email, "role": u.role, "iat": now, "exp": now + datetime.timedelta(hours=1)}, current_app.config["JWT_SECRET"], algorithm="HS256")
    return jsonify({"access_token": tok, "token_type": "bearer"}), 200
@users_bp.get("/me")
@require_internal_token
@require_user_jwt
def get_me():
    u = db.session.get(User, g.user_id)
    if not u: return jsonify({"error": "User not found"}), 404
    return jsonify(u.to_dict()), 200
