from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt

from scripts.db import db
from models.weekday_offer import WeekdayOffer
from schemas import WeekdayOfferSchema, WeekdayOfferCreateSchema

blp = Blueprint("weekday_offers", "weekday_offers", url_prefix="/api/weekday-offers")

# =========================
# Resource
# =========================
@blp.route("")
class WeekdayOfferListResource(MethodView):

    @blp.response(200, WeekdayOfferSchema(many=True))
    def get(self):
        """Return all active weekday offers (public)."""
        return WeekdayOffer.query.filter_by(active=True).all()

    @jwt_required()
    @blp.arguments(WeekdayOfferCreateSchema)
    @blp.response(201, WeekdayOfferSchema)
    def post(self, data):
        """Create a new WeekdayOffer (admin only)."""
        claims = get_jwt()
        if claims.get("role") != "admin":
            abort(403, message="Admin access required")

        offer = WeekdayOffer(
            title=data["title"],
            description=data.get("description"),
            discount_percentage=data["discount_percentage"],
            valid_from=data["valid_from"],
            valid_to=data["valid_to"],
            active=True,
        )

        db.session.add(offer)
        db.session.commit()

        return offer
