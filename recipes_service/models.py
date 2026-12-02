from datetime import datetime, timezone
from recipes_service.extensions import db
class Recipe(db.Model):
    __tablename__ = "recipes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    ingredients = db.Column(db.Text, nullable=False, default="")
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Boolean, nullable=False, default=True)
    owner_id = db.Column(db.Integer, nullable=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    def to_dict(self):
        return {"id": self.id, "title": self.title, "ingredients": self.ingredients, "instructions": self.instructions, "is_public": self.is_public, "owner_id": self.owner_id}
