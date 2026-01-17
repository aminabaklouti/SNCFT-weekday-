# Create the TrainTrip SQLAlchemy model for the project
# "SNCFT Weekday Booster".
#
# Requirements:
# - Use Flask-SQLAlchemy
# - Import the shared `db` object
# - Table name must be "train_trips"
#
# Columns:
# - id : UUID (primary key)
# - train_number : string (not null)
# - departure_time : datetime (not null)
# - is_weekday : boolean (not null)
#
# Foreign keys:
# - departure_station_id → stations.id (not null)
# - arrival_station_id → stations.id (not null)
#
# Constraints:
# - Do NOT add relationships yet
# - Do NOT add routes
# - Do NOT add business logic
# - Keep the code clean, minimal, and academic
#
# Return only valid Python code.
import uuid
from scripts.db import db

class TrainTrip(db.Model):
    __tablename__ = "train_trips"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    train_number = db.Column(db.String(50), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    is_weekday = db.Column(db.Boolean, nullable=False)

    departure_station_id = db.Column(db.String(36), db.ForeignKey("stations.id"), nullable=False)
    arrival_station_id = db.Column(db.String(36), db.ForeignKey("stations.id"), nullable=False)


    departure_station = db.relationship(
        "Station",
        foreign_keys=[departure_station_id],
        lazy="joined"
    )
    arrival_station = db.relationship(
        "Station",
        foreign_keys=[arrival_station_id],
        lazy="joined"
    )