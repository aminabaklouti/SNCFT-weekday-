# Create the User SQLAlchemy model for the project
# "SNCFT Weekday Booster".
#
# Requirements:
# - Use Flask-SQLAlchemy
# - Import the shared `db` object
# - Table name must be "users"
#
# Columns:
# - id : UUID (primary key)
# - email : string (unique, not null)
# - password_hash : string (not null)
# - role : string (not null, default = "passenger")
# - created_at : datetime
# - last_login : datetime (nullable)
#
# Behavior:
# - Add a property `is_admin` returning True if role == "admin"
# - Add a method `set_password(password)` using werkzeug.security
# - Add a method `check_password(password)` using werkzeug.security
#
# Constraints:
# - Do NOT add routes
# - Do NOT add JWT logic
# - Do NOT add business logic
# - Keep the code clean, minimal, and academic
#
# Return only valid Python code.
import uuid
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from scripts.db import db
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(50), nullable=False, default="passenger")

    @property
    def is_admin(self):
        return self.role == "admin"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)