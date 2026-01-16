from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt

from models.station import Station
from scripts.db import db
from schemas import StationSchema, StationCreateSchema

blp = Blueprint("stations", "stations", url_prefix="/api/stations")


# =========================
# Resource
# =========================
@blp.route("")
class StationListResource(MethodView):

    @blp.response(200, StationSchema(many=True))
    def get(self):
        """Return all stations."""
        return Station.query.all()

    @jwt_required()
    @blp.arguments(StationCreateSchema)
    @blp.response(201, StationSchema)
    def post(self, data):
        """Create a new station (admin only)."""
        claims = get_jwt()
        if claims.get("role") != "admin":
            abort(403, message="Admin access required")

        station = Station(
            name=data["name"],
            city=data.get("city"),
            latitude=data["latitude"],
            longitude=data["longitude"],
        )

        db.session.add(station)
        db.session.commit()

        return station
