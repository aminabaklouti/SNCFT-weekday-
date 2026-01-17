from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt
from sqlalchemy.orm import joinedload  # ✅ AJOUTEZ CETTE LIGNE

from models.train_trip import TrainTrip
from models.station import Station
from scripts.db import db
from schemas import TrainTripSchema, TrainTripCreateSchema

blp = Blueprint("train_trips", "train_trips", url_prefix="/api/train-trips")


@blp.route("")
class TrainTripListResource(MethodView):

    @blp.response(200, TrainTripSchema(many=True))
    def get(self):
        """Return all train trips."""
        # ✅ MODIFIEZ CETTE LIGNE
        return TrainTrip.query.options(
            joinedload(TrainTrip.departure_station),
            joinedload(TrainTrip.arrival_station)
        ).all()

    @jwt_required()
    @blp.arguments(TrainTripCreateSchema)
    @blp.response(201, TrainTripSchema)
    def post(self, data):
        """Create a new TrainTrip (admin only)."""

        claims = get_jwt()
        if claims.get("role") != "admin":
            abort(403, message="Admin access required")

        departure_station = Station.query.get(data["departure_station_id"])
        if not departure_station:
            abort(400, message="Departure station not found")

        arrival_station = Station.query.get(data["arrival_station_id"])
        if not arrival_station:
            abort(400, message="Arrival station not found")

        trip = TrainTrip(
            train_number=data["train_number"],
            departure_time=data["departure_time"],
            is_weekday=data["is_weekday"],
            departure_station_id=data["departure_station_id"],
            arrival_station_id=data["arrival_station_id"],
        )

        db.session.add(trip)
        db.session.commit()

        return trip