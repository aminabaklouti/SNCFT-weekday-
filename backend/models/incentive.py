#Create the Incentive SQLAlchemy model for the project
#"SNCFT Weekday Booster".

#Requirements:
#- Use Flask-SQLAlchemy
#- Import the shared `db` object
#- Table name must be "incentives"

#Columns:
#- id : UUID (primary key)
#- name : string (not null)
#- condition : text (not null)
#- reward_type : string (not null)
#- reward_value : float (not null)
#- active : boolean (default = True)

#Constraints:
#- Do NOT add relationships yet
#- Do NOT add routes
#- Do NOT add JWT logic
#- Do NOT add business logic
#- Keep the code clean, minimal, and academic
#Return only valid Python code.
import uuid
from scripts.db import db
class Incentive(db.Model):
    __tablename__ = "incentives"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(200), nullable=False)
    condition = db.Column(db.Text, nullable=False)
    reward_type = db.Column(db.String(100), nullable=False)
    reward_value = db.Column(db.Float, nullable=False)
    active = db.Column(db.Boolean, default=True)


