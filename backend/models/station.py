# Create the Station SQLAlchemy model for the project
# "SNCFT Weekday Booster".
#
# Requirements:
# - Use Flask-SQLAlchemy
# - Import the shared `db` object
# - Table name must be "stations"
#
# Columns:
# - id : UUID (primary key)
# - name : string (not null)
# - city : string (nullable)
# - latitude : float (not null)
# - longitude : float (not null)
#
# Constraints:
# - Do NOT add routes
# - Do NOT add relationships yet
# - Do NOT add business logic
# - Keep the code clean, minimal, and academic
#
# Return only valid Python code.
import uuid
from scripts.db import db
class Station(db.Model):
    __tablename__ = "stations"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100), nullable=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False) 
