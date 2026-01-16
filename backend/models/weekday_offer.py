#Create the WeekdayOffer SQLAlchemy model for the project "SNCFT Weekday Booster".
#Requirements:
#- Use Flask-SQLAlchemy
#- Import the shared `db` object
#- Table name must be "weekday_offers"

#Columns:
#- id : UUID (primary key)
#- title : string (not null)
#- description : text (nullable)
#- discount_percentage : float (not null)
#- valid_from : datetime (not null)
#- valid_to : datetime (not null)
#- active : boolean (default = True)

#Constraints:
#- Do NOT add relationships yet
#- Do NOT add routes
#- Do NOT add business logic
#- Keep the code clean, minimal, and academic

#Return only valid Python code.
import uuid
from datetime import datetime
from scripts.db import db
class WeekdayOffer(db.Model):
    __tablename__ = "weekday_offers"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    discount_percentage = db.Column(db.Float, nullable=False)
    valid_from = db.Column(db.DateTime, nullable=False)
    valid_to = db.Column(db.DateTime, nullable=False)
    active = db.Column(db.Boolean, default=True)


