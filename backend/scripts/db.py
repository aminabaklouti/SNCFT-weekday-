# Create a database initialization file for a Flask project
# called "SNCFT Weekday Booster".
#
# Requirements:
# - Use Flask-SQLAlchemy
# - Create a single SQLAlchemy instance named `db`
# - Do NOT create tables here
# - Do NOT initialize the Flask app here
# - This file must only define the database object
# - Keep the code minimal and clean
#
# Add a short comment explaining the purpose of this file.
#
# Return only valid Python code.
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()