# Create the RewardEvent SQLAlchemy model for the project
# "SNCFT Weekday Booster".
#
# Requirements:
# - Use Flask-SQLAlchemy
# - Import the shared `db` object
# - Table name must be "reward_events"
#
# Columns:
# - id : UUID (primary key)
# - user_id : UUID (foreign key -> users.id, not null)
# - incentive_id : UUID (foreign key -> incentives.id, not null)
# - granted_at : datetime (default = now)
#
# Meaning:
# - A RewardEvent represents a reward actually granted to a user
# - It is a historical event, not a rule
#
# Constraints:
# - Do NOT add relationships yet
# - Do NOT add routes
# - Do NOT add JWT logic
# - Do NOT add business logic
# - Keep the code clean, minimal, and academic
#
# Return only valid Python code.
import uuid
from datetime import datetime
from scripts.db import db

class RewardEvent(db.Model):
    __tablename__ = "reward_events"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    user_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id"),
        nullable=False,
    )

    user_trip_id = db.Column(                    
        db.String(36),
        db.ForeignKey("user_trips.id"),
        nullable=False,
        unique=True,                             
    )

    incentive_id = db.Column(
        db.String(36),
        db.ForeignKey("incentives.id"),
        nullable=False,
    )

    granted_at = db.Column(db.DateTime, default=datetime.utcnow)

