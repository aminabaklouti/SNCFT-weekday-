from datetime import datetime

from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.orm import joinedload

from scripts.db import db
from models.user_trip import UserTrip
from models.train_trip import TrainTrip
from models.weekday_offer import WeekdayOffer
from models.reward_event import RewardEvent
from models.incentive import Incentive
from schemas import (
    UserTripCreateSchema,
    UserTripSchema,
    RewardEventSchema,
    WeekdayStatusSchema,
)

blp = Blueprint("user_trips", "user_trips", url_prefix="/api/user-trips")


# =========================
# List + Declare user trip
# =========================
@blp.route("")
class UserTripListResource(MethodView):

    @jwt_required()
    @blp.response(200, UserTripSchema(many=True))
    def get(self):
        """Return all declared trips for the authenticated user."""
        user_id = get_jwt_identity()
        if not user_id:
            abort(401, message="Invalid token")

        user_trips = (
            UserTrip.query
            .options(
                joinedload(UserTrip.train_trip).joinedload(TrainTrip.departure_station),
                joinedload(UserTrip.train_trip).joinedload(TrainTrip.arrival_station),
            )
            .filter_by(user_id=user_id)
            .order_by(UserTrip.declared_at.desc())
            .all()
        )
        return user_trips

    @jwt_required()
    @blp.arguments(UserTripCreateSchema)
    @blp.response(201, UserTripSchema)
    def post(self, data):
        """Declare a train trip for the authenticated user."""
        user_id = get_jwt_identity()
        if not user_id:
            abort(401, message="Invalid token")

        train = TrainTrip.query.get(data["train_trip_id"])
        if not train:
            abort(404, message="TrainTrip not found")

        user_trip = UserTrip(
            user_id=user_id,
            train_trip_id=data["train_trip_id"],
            declared_at=datetime.utcnow(),
        )

        db.session.add(user_trip)
        db.session.commit()

        return user_trip


# =========================
# Weekday status
# =========================
@blp.route("/<string:user_trip_id>/weekday-status")
class UserTripStatusResource(MethodView):

    @jwt_required()
    @blp.response(200, WeekdayStatusSchema)
    def get(self, user_trip_id):
        """Return whether a user trip is a weekday trip."""
        user_trip = UserTrip.query.get(user_trip_id)
        if not user_trip:
            abort(404, message="UserTrip not found")

        if get_jwt_identity() != user_trip.user_id:
            abort(403, message="Forbidden")

        train = TrainTrip.query.get(user_trip.train_trip_id)
        if not train:
            abort(404, message="TrainTrip not found")

        return {
            "user_trip_id": user_trip.id,
            "train_trip_id": train.id,
            "is_weekday": bool(train.is_weekday),
        }


# =========================
# Apply reward
# =========================
@blp.route("/<string:user_trip_id>/apply-reward")
class UserTripApplyRewardResource(MethodView):

    @jwt_required()
    @blp.response(201, RewardEventSchema)
    def post(self, user_trip_id):
        """Apply a reward to an eligible weekday user trip."""
        user_trip = UserTrip.query.get(user_trip_id)
        if not user_trip:
            abort(404, message="UserTrip not found")

        if get_jwt_identity() != user_trip.user_id:
            abort(403, message="Forbidden")

        train = TrainTrip.query.get(user_trip.train_trip_id)
        if not train:
            abort(404, message="TrainTrip not found")

        if not train.is_weekday:
            abort(400, message="TrainTrip is not a weekday trip")

        if not WeekdayOffer.query.filter_by(active=True).first():
            abort(400, message="No active WeekdayOffer found")

        incentive = (
            Incentive.query
            .filter(Incentive.active.is_(True), Incentive.name.ilike("%weekday%"))
            .first()
            or Incentive.query.filter_by(active=True).first()
        )

        if not incentive:
            abort(400, message="No active Incentive configured")

        existing = RewardEvent.query.filter_by(user_trip_id=user_trip.id).first()
        if existing:
            abort(409, message="Reward already granted for this trip")

        reward = RewardEvent(
            user_id=user_trip.user_id,
            user_trip_id=user_trip.id,
            incentive_id=incentive.id,
            granted_at=datetime.utcnow(),
        )

        db.session.add(reward)
        db.session.commit()

        return reward
