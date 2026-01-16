# Create a Flask API resource to manage Incentives for the project
# "SNCFT Weekday Booster".

# Endpoints:
# - POST /api/incentives
# - GET /api/incentives

# POST Behavior:
# - Require JWT authentication
# - Require admin role
# - Accept JSON with:
#   {
#     "name": string,
#     "condition": string,
#     "reward_type": string,
#     "reward_value": number
#   }
# - Create an Incentive with active = True
# - Save to database
# - Return created Incentive

# GET Behavior:
# - Require JWT authentication
# - Return all incentives

# Constraints:
# - Use Flask Blueprint
# - Use SQLAlchemy Incentive model
# - Enforce admin-only creation
# - Keep the code clean, minimal, and academic

# Return only valid Python code.

from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt

from scripts.db import db
from models.incentive import Incentive
from schemas import IncentiveSchema, IncentiveCreateSchema

blp = Blueprint("incentives", "incentives", url_prefix="/api/incentives")


# =========================
# Helpers
# =========================
def _require_admin():
    claims = get_jwt()
    if claims.get("role") != "admin":
        abort(403, message="Forbidden")


# =========================
# Resource
# =========================
@blp.route("")
class IncentiveListResource(MethodView):

    @jwt_required()
    @blp.response(200, IncentiveSchema(many=True))
    def get(self):
        """Return all incentives (authenticated users)."""
        return Incentive.query.all()

    @jwt_required()
    @blp.arguments(IncentiveCreateSchema)
    @blp.response(201, IncentiveSchema)
    def post(self, data):
        """Create a new incentive (admin only)."""
        _require_admin()

        incentive = Incentive(
            name=data["name"],
            condition=data["condition"],
            reward_type=data["reward_type"],
            reward_value=data["reward_value"],
            active=True,
        )

        db.session.add(incentive)
        db.session.commit()

        return incentive
