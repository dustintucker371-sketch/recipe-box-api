from flask import Blueprint, current_app, g, jsonify, request
from recipes_service.auth import require_service_and_user
from recipes_service.extensions import cache, db
from recipes_service.models import Recipe
recipes_bp = Blueprint("recipes", __name__)
def _key(oid): return f"recipes:owner:{oid}"
@recipes_bp.get("/health")
def health(): return jsonify({"status": "ok", "service": "recipes_service"})
@recipes_bp.get("/recipes")
@recipes_bp.get("/recipes/mine")
@require_service_and_user
def list_recipes():
    k = _key(g.user_id)
    c = cache.get(k)
    if c is not None:
        current_app.logger.info(f"[recipes_service] CACHE_HIT key={k}")
        return jsonify({"recipes": c, "meta": {"source": "recipes_service"}}), 200
    current_app.logger.info(f"[recipes_service] CACHE_MISS key={k}")
    rows = Recipe.query.filter_by(owner_id=g.user_id).order_by(Recipe.id).all()
    ser = [r.to_dict() for r in rows]
    cache.set(k, ser)
    return jsonify({"recipes": ser, "meta": {"source": "recipes_service"}}), 200
@recipes_bp.get("/recipes/<int:recipe_id>")
@require_service_and_user
def get_recipe(recipe_id):
    r = db.session.get(Recipe, recipe_id)
    if not r: return jsonify({"error": "Recipe not found"}), 404
    if not r.is_public and r.owner_id != g.user_id and g.user_role != "admin": return jsonify({"error": "USER_FORBIDDEN", "message": "Not owner of private recipe"}), 403
    d = r.to_dict()
    d["meta"] = {"source": "recipes_service"}
    return jsonify(d), 200
@recipes_bp.post("/recipes")
@require_service_and_user
def create_recipe():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title: return jsonify({"error": "title is required"}), 400
    r = Recipe(title=title, ingredients=data.get("ingredients", ""), instructions=data.get("instructions", ""), is_public=bool(data.get("is_public", True)), owner_id=g.user_id)
    db.session.add(r)
    db.session.commit()
    cache.delete(_key(g.user_id))
    d = r.to_dict()
    d["meta"] = {"source": "recipes_service"}
    return jsonify(d), 201
@recipes_bp.put("/recipes/<int:recipe_id>")
@require_service_and_user
def update_recipe(recipe_id):
    r = db.session.get(Recipe, recipe_id)
    if not r: return jsonify({"error": "Recipe not found"}), 404
    if r.owner_id != g.user_id and g.user_role != "admin": return jsonify({"error": "USER_FORBIDDEN", "message": "Not owner of recipe"}), 403
    data = request.get_json(silent=True) or {}
    if "title" in data:
        t = (data.get("title") or "").strip()
        if not t: return jsonify({"error": "title cannot be empty"}), 400
        r.title = t
    if "ingredients" in data: r.ingredients = data["ingredients"]
    if "instructions" in data: r.instructions = data["instructions"]
    if "is_public" in data: r.is_public = bool(data["is_public"])
    db.session.commit()
    cache.delete(_key(r.owner_id))
    d = r.to_dict()
    d["meta"] = {"source": "recipes_service"}
    return jsonify(d), 200
@recipes_bp.delete("/recipes/<int:recipe_id>")
@require_service_and_user
def delete_recipe(recipe_id):
    r = db.session.get(Recipe, recipe_id)
    if not r: return jsonify({"error": "Recipe not found"}), 404
    if r.owner_id != g.user_id and g.user_role != "admin": return jsonify({"error": "USER_FORBIDDEN", "message": "Not owner of recipe"}), 403
    oid = r.owner_id
    db.session.delete(r)
    db.session.commit()
    cache.delete(_key(oid))
    return jsonify({"deleted": True, "id": recipe_id}), 200
