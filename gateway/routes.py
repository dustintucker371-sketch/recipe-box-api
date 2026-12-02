import asyncio, time, httpx
from flask import Blueprint, current_app, jsonify, request
gateway_bp = Blueprint("gateway", __name__)
def _h(fwd=True):
    h = {"X-Internal-Service-Token": current_app.config["INTERNAL_SERVICE_TOKEN"]}
    if fwd and "Authorization" in request.headers: h["Authorization"] = request.headers["Authorization"]
    return h
async def _fetch(c, src, url, h, t):
    try:
        r = await asyncio.wait_for(c.get(url, headers=h), timeout=t)
        if r.status_code >= 400: return {"status": "http_error", "data": None, "error": {"source": src, "code": "DOWNSTREAM_HTTP_ERROR", "message": f"{src} returned HTTP {r.status_code}", "http_status": r.status_code}}
        return {"status": "ok", "data": r.json(), "error": None}
    except asyncio.TimeoutError: return {"status": "timeout", "data": None, "error": {"source": src, "code": "DOWNSTREAM_TIMEOUT", "message": f"Timed out calling {src}_service after {int(t*1000)}ms"}}
    except httpx.RequestError: return {"status": "unreachable", "data": None, "error": {"source": src, "code": "DOWNSTREAM_UNREACHABLE", "message": f"Failed to connect to {src}_service"}}
@gateway_bp.get("/health")
def health(): return jsonify({"status": "ok", "service": "gateway"})
@gateway_bp.post("/register")
@gateway_bp.post("/login")
async def proxy_auth():
    t = f"{current_app.config['USERS_SERVICE_URL']}{request.path}"
    async with httpx.AsyncClient() as c:
        try:
            r = await c.post(t, json=request.get_json(silent=True) or {}, headers=_h(False), timeout=2.0)
            return jsonify(r.json()), r.status_code
        except httpx.RequestError: return jsonify({"error": "users_service unreachable"}), 503
@gateway_bp.get("/users/me")
async def proxy_users_me():
    t = f"{current_app.config['USERS_SERVICE_URL']}/me"
    async with httpx.AsyncClient() as c:
        try:
            r = await c.get(t, headers=_h(), timeout=1.0)
            return jsonify(r.json()), r.status_code
        except httpx.RequestError: return jsonify({"error": "users_service unreachable"}), 503
@gateway_bp.route("/recipes", methods=["GET", "POST"])
@gateway_bp.route("/recipes/<int:recipe_id>", methods=["GET", "PUT", "DELETE"])
async def proxy_recipes(recipe_id=None):
    t = f"{current_app.config['RECIPES_SERVICE_URL']}{request.path}"
    async with httpx.AsyncClient() as c:
        try:
            if request.method == "POST": r = await c.post(t, json=request.get_json(silent=True) or {}, headers=_h(), timeout=1.0)
            elif request.method == "PUT": r = await c.put(t, json=request.get_json(silent=True) or {}, headers=_h(), timeout=1.0)
            elif request.method == "DELETE": r = await c.delete(t, headers=_h(), timeout=1.0)
            else: r = await c.get(t, headers=_h(), timeout=1.0)
            return jsonify(r.json()), r.status_code
        except httpx.RequestError: return jsonify({"error": "recipes_service unreachable"}), 503
@gateway_bp.get("/me")
async def composed_me():
    if not request.headers.get("Authorization", "").startswith("Bearer "): return jsonify({"error": "Missing or invalid Authorization header"}), 401
    h = _h(True)
    u_url = f"{current_app.config['USERS_SERVICE_URL']}/me"
    r_url = f"{current_app.config['RECIPES_SERVICE_URL']}/recipes/mine"
    async with httpx.AsyncClient() as c: u_out, r_out = await asyncio.gather(_fetch(c, "users", u_url, h, current_app.config["USERS_TIMEOUT_SECONDS"]), _fetch(c, "recipes", r_url, h, current_app.config["RECIPES_TIMEOUT_SECONDS"]))
    u_data = u_out["data"] if u_out["status"] == "ok" else None
    r_data = r_out["data"].get("recipes", []) if r_out["status"] == "ok" and isinstance(r_out["data"], dict) else None
    cnt = sum(1 for o in (u_out, r_out) if o["status"] == "ok")
    comp, sc = ("full", 200) if cnt == 2 else ("partial", 200) if cnt == 1 else ("none", 503)
    errs = [o["error"] for o in (u_out, r_out) if o["status"] != "ok" and o["error"]]
    return jsonify({"user": u_data, "recipes": r_data, "meta": {"completeness": comp, "sources": {"users": u_out["status"], "recipes": r_out["status"]}, "errors": errs}}), sc
@gateway_bp.get("/slow_batch")
async def slow_batch():
    base = current_app.config["SLOW_SERVICE_BASE_URL"]
    tout = current_app.config["SLOW_BATCH_TIMEOUT_SECONDS"]
    async def one(c, i):
        try:
            r = await asyncio.wait_for(c.get(f"{base}/slow?id={i+1}"), timeout=tout)
            return {"index": i, "status": r.status_code, "timed_out": False, "data": r.json()}
        except asyncio.TimeoutError: return {"index": i, "status": None, "timed_out": True, "data": None}
        except httpx.RequestError: return {"index": i, "status": None, "timed_out": False, "data": {"error": "ConnectError"}}
    s = time.perf_counter()
    async with httpx.AsyncClient() as c: res = await asyncio.gather(*(one(c, i) for i in range(3)))
    return jsonify({"count": len(res), "results": res, "elapsed_seconds": round(time.perf_counter()-s, 4)}), 200
