# Create a database initialization script for the project
# "SNCFT Weekday Booster".
#
# Goal:
# - Create all database tables defined by SQLAlchemy models
# - This script will be run manually (python scripts/init_db.py)
#
# Requirements:
# - Import the Flask application using create_app()
# - Import the shared `db` object
# - Use app.app_context()
# - Call db.create_all()
# - Print clear console messages
#
# Constraints:
# - Do NOT add routes
# - Do NOT add business logic
# - Do NOT start the Flask server
# - Keep the code simple and academic
#
# Return only valid Python code.
from backend.app import create_app
from scripts.db import db
app = create_app()
with app.app_context():
    db.create_all()
    print("Database tables created successfully.")

