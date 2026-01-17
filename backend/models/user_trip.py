# Create the UserTrip SQLAlchemy model for the project
# "SNCFT Weekday Booster".
#
# Requirements:
# - Use Flask-SQLAlchemy
# - Import the shared `db` object
# - Table name must be "user_trips"
#
# Columns:
# - id : UUID (primary key)
# - user_id : UUID (foreign key -> users.id, not null)
# - train_trip_id : UUID (foreign key -> train_trips.id, not null)
# - declared_at : datetime (default = now)
#
# Meaning:
# - A UserTrip represents a train trip declared by a user
# - It is used to detect weekday travel and trigger rewards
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

class UserTrip(db.Model):
    __tablename__ = "user_trips"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    train_trip_id = db.Column(db.String(36), db.ForeignKey("train_trips.id"), nullable=False)
    declared_at = db.Column(db.DateTime, default=datetime.utcnow)


    train_trip = db.relationship("TrainTrip", lazy="joined")
