from flask.views import MethodView
from flask_smorest import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity

from models.reward_event import RewardEvent
from schemas import RewardEventSchema

blp = Blueprint("reward_events", "reward_events", url_prefix="/api/reward-events")


@blp.route("")
class RewardEventListResource(MethodView):

    @jwt_required()
    @blp.response(200, RewardEventSchema(many=True))
    def get(self):
        """Return reward events for the authenticated user,
        ordered by granted_at descending.
        """
        user_id = get_jwt_identity()

        return (
            RewardEvent.query
            .filter_by(user_id=user_id)
            .order_by(RewardEvent.granted_at.desc())
            .all()
        )
