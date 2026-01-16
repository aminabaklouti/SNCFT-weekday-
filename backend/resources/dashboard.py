from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt_identity

from models.user import User
from models.user_trip import UserTrip
from models.train_trip import TrainTrip
from models.reward_event import RewardEvent 

from schemas import DashboardSchema

blp = Blueprint("dashboard", "dashboard", url_prefix="/api/dashboard")


@blp.route("/me")
class DashboardResource(MethodView):

    @jwt_required()
    @blp.response(200, DashboardSchema)
    def get(self):
        user_id = get_jwt_identity()
        if not user_id:
            abort(401, message="Invalid token")

        user = User.query.get(user_id)
        if not user:
            abort(404, message="User not found")

        # User trips
        user_trips = (
            UserTrip.query
            .filter_by(user_id=user_id)
            .order_by(UserTrip.declared_at.desc())
            .all()
        )

        total_trips = len(user_trips)

        recent_trips = []
        weekday_trips = 0

        for ut in user_trips[:5]:
            train = TrainTrip.query.get(ut.train_trip_id)
            is_weekday = bool(train.is_weekday) if train else False

            if is_weekday:
                weekday_trips += 1

            recent_trips.append({
                "id": ut.id,
                "train_trip_id": ut.train_trip_id,
                "train_number": train.train_number if train else None,
                "is_weekday": is_weekday,
                "declared_at": ut.declared_at,
            })

        # Accurate weekday count if more than 5 trips
        if total_trips > 5:
            weekday_trips = (
                TrainTrip.query
                .join(UserTrip, TrainTrip.id == UserTrip.train_trip_id)
                .filter(
                    UserTrip.user_id == user_id,
                    TrainTrip.is_weekday.is_(True)
                )
                .count()
            )

        rewards_q = (
            RewardEvent.query
            .filter_by(user_id=user_id)
            .order_by(RewardEvent.granted_at.desc())
            .limit(5)
            .all()
        )

        rewards = [{
            "id": r.id,
            "incentive_id": r.incentive_id,
            "granted_at": r.granted_at,
        } for r in rewards_q]

        return {
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
            },
            "stats": {
                "total_trips": total_trips,
                "weekday_trips": weekday_trips,
                "rewards_count": RewardEvent.query.filter_by(user_id=user_id).count(),
            },
            "recent_trips": recent_trips,
            "rewards": rewards,
        }