## Step 1 — Conceptual Diagram (Use Case Diagram)

**Goal:**  
Create a conceptual UML use case diagram for the *SNCFT Weekday Booster* project to describe actors and system interactions.

**Tool:**  
GitHub Copilot + PlantUML

**Copilot Prompt Used:**

Create a UML use case diagram (PlantUML) for a project called
"SNCFT Weekday Booster".

Actors:
- Passenger
- Administrator
- SNCF GTFS Data Provider (external system)

Use cases for Passenger:
- Register / Login
- Consult weekday train offers
- View boosted weekday trains
- Earn weekday travel incentives
- View rewards or points

Use cases for Administrator:
- Create weekday train offers
- Update weekday incentive rules
- Manage boosted trains
- Monitor weekday travel usage

Use cases for SNCF GTFS Data Provider:
- Provide train schedules

The system encourages weekday travel instead of weekends.
Use a simple, clear, academic style.
Generate valid PlantUML code.

**Result:**  
A vertical UML use case diagram rendered using PlantUML and validated in VS Code.

## Step 2 — Conceptual Data Model (Domain / ER Diagram)

**Goal:**  
Define the conceptual data model of the *SNCFT Weekday Booster* project by identifying the main business entities, their attributes, and their relationships, including geographical stations with latitude and longitude.

**Tool:**  
GitHub Copilot + PlantUML

**Copilot Prompt Used:**

Create a conceptual ER diagram (PlantUML) for a project called
"SNCFT Weekday Booster".

This is a CONCEPTUAL (business-level) diagram, not a database schema.

Entities and attributes:

Entity User:
- id : UUID
- email : String
- password_hash : String
- role : Enum {passenger, admin}
- created_at : DateTime
- last_login : DateTime

Entity Station:
- id : UUID
- name : String
- city : String
- latitude : Float
- longitude : Float

Entity TrainTrip:
- id : UUID
- train_number : String
- departure_time : DateTime
- is_weekday : Boolean

Entity WeekdayOffer:
- id : UUID
- title : String
- description : Text
- discount_percentage : Float
- valid_from : DateTime
- valid_to : DateTime
- active : Boolean

Entity Incentive:
- id : UUID
- name : String
- condition : String
- reward_type : Enum {points, discount}
- reward_value : Float

Entity UserTrip:
- id : UUID
- declared_at : DateTime

Entity RewardEvent:
- id : UUID
- granted_at : DateTime

Relationships with clear meaning:

- A TrainTrip departs from ONE Station (departure station)
- A TrainTrip arrives at ONE Station (arrival station)

- A WeekdayOffer can apply to MANY TrainTrip
- A TrainTrip can have ZERO or ONE active WeekdayOffer

- A User declares MANY UserTrip
- A UserTrip refers to ONE TrainTrip

- A User receives MANY RewardEvent
- An Incentive generates MANY RewardEvent

Use meaningful relationship names (declares, applies to, receives, generates).
Use vertical layout.
Use a clean academic style.
Generate valid PlantUML code.

**Result:**  
A vertical conceptual ER diagram including users, train trips, stations (with latitude and longitude), weekday offers, incentives, and reward events, rendered using PlantUML and validated in VS Code.

## Step 3  — Relation Database diagram

**Goal:**
Design the physical relational database schema for the SNCFT Weekday Booster project, defining tables, primary keys, foreign keys, data types, and cardinalities, ready for implementation with SQLite / SQLAlchemy.

**Tool:**
GitHub Copilot + PlantUML

**Copilot Prompt Used:**

Create a RELATIONAL DATABASE diagram (PlantUML) for the project
"SNCFT Weekday Booster".

This is a PHYSICAL relational schema with tables, primary keys,
foreign keys, and data types (not a conceptual diagram).

Tables and columns:

Table users:

id : UUID (PK)

email : VARCHAR (UNIQUE, NOT NULL)

password_hash : VARCHAR (NOT NULL)

role : VARCHAR (NOT NULL)

created_at : DATETIME

last_login : DATETIME

Table stations:

id : UUID (PK)

name : VARCHAR (NOT NULL)

city : VARCHAR

latitude : FLOAT

longitude : FLOAT

Table weekday_offers:

id : UUID (PK)

title : VARCHAR

description : TEXT

discount_percentage : FLOAT

valid_from : DATETIME

valid_to : DATETIME

active : BOOLEAN

Table train_trips:

id : UUID (PK)

train_number : VARCHAR (NOT NULL)

departure_time : DATETIME (NOT NULL)

is_weekday : BOOLEAN

departure_station_id : UUID (FK → stations.id)

arrival_station_id : UUID (FK → stations.id)

weekday_offer_id : UUID (FK → weekday_offers.id, nullable)

Table user_trips:

id : UUID (PK)

user_id : UUID (FK → users.id)

trip_id : UUID (FK → train_trips.id)

declared_at : DATETIME

Table incentives:

id : UUID (PK)

name : VARCHAR

condition : TEXT

reward_type : VARCHAR

reward_value : FLOAT

Table reward_events:

id : UUID (PK)

user_id : UUID (FK → users.id)

incentive_id : UUID (FK → incentives.id)

granted_at : DATETIME

Cardinalities to respect:

stations 1 → N train_trips (departure_station_id)

stations 1 → N train_trips (arrival_station_id)

weekday_offers 1 → N train_trips

users 1 → N user_trips

train_trips 1 → N user_trips

users 1 → N reward_events

incentives 1 → N reward_events

Use crow-foot notation.
Use vertical layout.
Use a clean, academic style.
Generate valid PlantUML code.

**Result:**
A vertical relational database diagram showing all tables, attributes, primary keys, foreign keys, and cardinalities, rendered using PlantUML and validated in VS Code.


## Step 4  — Application Configuration (config.py)
**Goal:**
Create a centralized configuration file for the SNCFT Weekday Booster Flask API to manage environment variables, database connection, JWT authentication, Swagger/OpenAPI settings, and CORS configuration.

**Tool:**
GitHub Copilot + Flask + python-dotenv

**Copilot Prompt Used:**

Write a config.py for a Flask API project called "SNCFT Weekday Booster".

Requirements:
- Use python-dotenv to load environment variables (.env)
- Provide a Config class
- Include:
  - PROPAGATE_EXCEPTIONS = True
  - API_TITLE = "SNCFT Weekday Booster API"
  - API_VERSION = "v1"
  - OPENAPI_VERSION = "3.0.3"
  - OPENAPI_URL_PREFIX = "/"
  - OPENAPI_SWAGGER_UI_PATH = "/swagger-ui/"
  - OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@4/"

Database:
- SQLALCHEMY_DATABASE_URI should come from env var DATABASE_URL
- Default DATABASE_URL = "sqlite:///data.db"
- SQLALCHEMY_TRACK_MODIFICATIONS = False

JWT:
- JWT_SECRET_KEY from env var JWT_SECRET_KEY
- Default JWT_SECRET_KEY = "change-me-please"

Also add:
- CORS_ORIGINS from env var (default "*")

Return only valid Python code with clear comments.


**Result:**
A functional config.py file using a Config class, successfully loaded by Python.
The configuration was validated by importing the class and confirming that SQLALCHEMY_DATABASE_URI defaults correctly to sqlite:///data.db.

## Step 5 — Flask Application Entry Point (app.py)

**Goal:**  
Create the main Flask application entry point for the *SNCFT Weekday Booster* project using the application factory pattern, ensuring proper initialization of configuration, database, JWT authentication, and CORS, with a minimal health check endpoint.

**Tool:**  
GitHub Copilot + Flask + Flask-JWT-Extended + Flask-CORS + SQLAlchemy

**Copilot Prompt Used:**

Create the Flask application entry point for a project called  
"SNCFT Weekday Booster".

Requirements:
- Use Flask
- Use the application factory pattern (create_app)
- Load configuration from config.py (Config class)
- Initialize SQLAlchemy using the shared `db` object
- Initialize JWTManager (flask-jwt-extended)
- Enable CORS using Flask-CORS
- Create database tables at startup

Routing:
- Add a simple health check route at "/health"
  returning JSON {"status": "ok"}

Constraints:
- Do NOT register any blueprints yet
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Add clear comments explaining each step.

Return only valid Python code.

**Result:**  
A functional Flask application entry point (`app.py`) using the application factory pattern.  
The application starts correctly, initializes configuration, database, JWT, and CORS, creates database tables at startup, and exposes a working `/health` endpoint returning `{ "status": "ok" }`, validated via browser and local testing.

## Step 6 — User Model (users table)

**Goal:**  
Create the User SQLAlchemy model for the *SNCFT Weekday Booster* project including secure password handling and role management.

**Tool:**  
GitHub Copilot + Flask-SQLAlchemy + Werkzeug

**Copilot Prompt Used:**

Create the User SQLAlchemy model for the project
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared `db` object
- Table name must be "users"

Columns:
- id : UUID (primary key)
- email : string (unique, not null)
- password_hash : string (not null)
- role : string (not null, default = "passenger")
- created_at : datetime
- last_login : datetime (nullable)

Behavior:
- Add a property `is_admin` returning True if role == "admin"
- Add a method `set_password(password)` using werkzeug.security
- Add a method `check_password(password)` using werkzeug.security

Constraints:
- Do NOT add routes
- Do NOT add JWT logic
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

**Result:**  
A clean User model was created with UUID primary key, secure password hashing, and role handling.  
The model was tested using a Python shell by creating a user, hashing a password, verifying credentials, and confirming the database table creation in SQLite.

## Step 7 — Station Model (SQLAlchemy)

**Goal:**
Create the Station SQLAlchemy model for the SNCFT Weekday Booster project to represent railway stations with geographical coordinates, used as departure and arrival points for train trips.

**Tool:**
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

Create the Station SQLAlchemy model for the project
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared `db` object
- Table name must be "stations"

Columns:
- id : UUID (primary key)
- name : string (not null)
- city : string (nullable)
- latitude : float (not null)
- longitude : float (not null)

Constraints:
- Do NOT add relationships yet
- Do NOT add routes
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.


**Result:**
A clean and minimal Station SQLAlchemy model was created, representing SNCFT railway stations with latitude and longitude.
The model is ready to be referenced by train trips and future relational mappings.

## Step 8 — TrainTrip Model (SQLAlchemy)

**Goal:**
Create the TrainTrip SQLAlchemy model for the SNCFT Weekday Booster project to represent concrete train circulations between two stations, forming the core of the weekday incentive system.

**Tool:**
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

Create the TrainTrip SQLAlchemy model for the project
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared `db` object
- Table name must be "train_trips"

Columns:
- id : UUID (primary key)
- train_number : string (not null)
- departure_time : datetime (not null)
- is_weekday : boolean (not null)

Foreign keys:
- departure_station_id → stations.id (not null)
- arrival_station_id → stations.id (not null)

Constraints:
- Do NOT add relationships yet
- Do NOT add routes
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.


**Result:**
A TrainTrip SQLAlchemy model was successfully created with foreign keys linking it to departure and arrival stations.
The model provides the structural foundation for weekday offers, user trips, and reward logic.

## Step 9 — WeekdayOffer Model (SQLAlchemy)

**Goal:**  
Create the `WeekdayOffer` database model for the *SNCFT Weekday Booster* project.  
This entity represents administrative weekday promotional offers applied to train trips (e.g. discounts to encourage weekday travel).

**Tool:**  
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

Create the WeekdayOffer SQLAlchemy model for the project  
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy  
- Import the shared `db` object  
- Table name must be "weekday_offers"

Columns:
- id : UUID (primary key)  
- title : string (not null)  
- description : text (nullable)  
- discount_percentage : float (not null)  
- valid_from : datetime (not null)  
- valid_to : datetime (not null)  
- active : boolean (default = True)

Constraints:
- Do NOT add relationships yet  
- Do NOT add routes  
- Do NOT add business logic  
- Keep the code clean, minimal, and academic

Return only valid Python code.

**Result:**  
A clean SQLAlchemy `WeekdayOffer` model was created, ready to be linked later to train trips.  
The model follows best practices used in class and is suitable for integration with Flask, SQLAlchemy, and future admin APIs.

## Step 10 — Incentive Model (Persistence Layer)

**Goal:**  
Create the `Incentive` SQLAlchemy model for the *SNCFT Weekday Booster* project.  
This model represents an **incentive rule** (points or discounts) that can later generate reward events for users.

**Tool:**  
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

Create the Incentive SQLAlchemy model for the project  
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared `db` object
- Table name must be "incentives"

Columns:
- id : UUID (primary key)
- name : string (not null)
- condition : text (not null)
- reward_type : string (not null)
- reward_value : float (not null)
- active : boolean (default = True)

Constraints:
- Do NOT add relationships yet
- Do NOT add routes
- Do NOT add JWT logic
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

**Result:**  
A clean and minimal `Incentive` SQLAlchemy model defining incentive rules, ready to be linked later to reward events and users.

## Step 11 — RewardEvent Model (Granted Rewards History)

**Goal:**  
Create the `RewardEvent` SQLAlchemy model for the *SNCFT Weekday Booster* project to represent **historical rewards actually granted to users**, clearly separating incentive rules from reward execution.

**Tool:**  
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

Create the RewardEvent SQLAlchemy model for the project  
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared `db` object
- Table name must be "reward_events"

Columns:
- id : UUID (primary key)
- user_id : UUID (foreign key -> users.id, not null)
- incentive_id : UUID (foreign key -> incentives.id, not null)
- granted_at : datetime (default = now)

Meaning:
- A RewardEvent represents a reward actually granted to a user
- It is a historical event, not a rule

Constraints:
- Do NOT add relationships yet
- Do NOT add routes
- Do NOT add JWT logic
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

**Result:**  
A clean `RewardEvent` SQLAlchemy model was created with UUID primary key and foreign keys to `users` and `incentives`.  
This model enables tracking historical reward grants and clearly separates **incentive definition** from **reward execution**, aligning with an academic, event-based design.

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

## Step 12 — Database Initialization Script (init_db.py)

**Goal:**  
Create a standalone database initialization script for the *SNCFT Weekday Booster* project to **create all database tables defined by the SQLAlchemy models**, without starting the Flask server.

This script is intended to be run manually during development.

**Tool:**  
GitHub Copilot + Flask + Flask-SQLAlchemy

**Copilot Prompt Used:**

Create a database initialization script for the project  
"SNCFT Weekday Booster".

Goal:
- Create all database tables defined by SQLAlchemy models
- This script will be run manually (python scripts/init_db.py)

Requirements:
- Import the Flask application using create_app()
- Import the shared `db` object
- Use app.app_context()
- Call db.create_all()
- Print clear console messages

Constraints:
- Do NOT add routes
- Do NOT add business logic
- Do NOT start the Flask server
- Keep the code simple and academic

Return only valid Python code.

**Result:**  
A clean `init_db.py` script was created to initialize the database schema using `db.create_all()` inside the Flask application context.  
This script enables controlled database setup and prepares the project for API testing with tools such as Insomnia.

## Step 12 — UserTrip Model (Declared User Trips)

**Goal:**  
Create the UserTrip SQLAlchemy model for the SNCFT Weekday Booster project to represent train trips declared by users, which are later used to detect weekday travel and trigger incentives or rewards.

**Tool:**  
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

```
Create the UserTrip SQLAlchemy model for the project
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared db object
- Table name must be "user_trips"
- Columns:
  - id : UUID (primary key)
  - user_id : UUID (foreign key -> users.id, not null)
  - train_trip_id : UUID (foreign key -> train_trips.id, not null)
  - declared_at : datetime (default = now)
- Meaning:
  - A UserTrip represents a train trip declared by a user
  - It is used to detect weekday travel and trigger rewards

Constraints:
- Do NOT add relationships yet
- Do NOT add routes
- Do NOT add JWT logic
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.
```

**Result:**  
A clean UserTrip SQLAlchemy model was created with foreign keys to users and train trips. This model provides the persistence layer required for future weekday detection and reward attribution logic.

---

## Step 13 — Incentive Model (Reward Rules)

**Goal:**  
Create the Incentive SQLAlchemy model for the SNCFT Weekday Booster project to represent reward rules (points, discounts, etc.) that can later generate reward events.

**Tool:**  
GitHub Copilot + Flask-SQLAlchemy

**Copilot Prompt Used:**

```
Create the Incentive SQLAlchemy model for the project
"SNCFT Weekday Booster".

Requirements:
- Use Flask-SQLAlchemy
- Import the shared db object
- Table name must be "incentives"
- Columns:
  - id : UUID (primary key)
  - name : string (not null)
  - condition : text (not null)
  - reward_type : string (not null)
  - reward_value : float (not null)
  - active : boolean (default = True)

Constraints:
- Do NOT add relationships yet
- Do NOT add routes
- Do NOT add JWT logic
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.
```

**Result:**  
A minimal and clean Incentive SQLAlchemy model was created to define reward rules, ready to be linked later to reward events.

---

## Step 14 — Database Initialization Script (init_db.py)

**Goal:**  
Create a standalone database initialization script for the SNCFT Weekday Booster project to create all database tables defined by the SQLAlchemy models, without starting the Flask server. This script is intended to be run manually during development.

**Tool:**  
GitHub Copilot + Flask + Flask-SQLAlchemy

**Copilot Prompt Used:**

```
Create a database initialization script for the project
"SNCFT Weekday Booster".

Goal:
- Create all database tables defined by SQLAlchemy models
- This script will be run manually (python scripts/init_db.py)

Requirements:
- Import the Flask application using create_app()
- Import the shared db object
- Use app.app_context()
- Call db.create_all()
- Print clear console messages

Constraints:
- Do NOT add routes
- Do NOT add business logic
- Do NOT start the Flask server
- Keep the code simple and academic

Return only valid Python code.
```

**Result:**  
A clean init_db.py script was created and successfully executed to initialize the SQLite database schema. This step prepared the project for API testing using Insomnia.

---

## Step 15 — User Registration Endpoint (/api/auth/register)

**Goal:**  
Create a simple authentication endpoint allowing users to register with email and password, persist the user in the database, and test the endpoint using Insomnia.

**Tool:**  
GitHub Copilot + Flask + SQLAlchemy + Werkzeug

**Copilot Prompt Used:**

```
Create an authentication blueprint for the project
"SNCFT Weekday Booster".

Goal:
- Provide a simple user registration endpoint
- This endpoint will be tested using Insomnia

Endpoint:
POST /api/auth/register

Input JSON:
{
  "email": "user@example.com",
  "password": "password123"
}

Behavior:
- Validate required fields
- Check if email already exists
- Create a User SQLAlchemy object
- Hash the password using User.set_password()
- Save the user in the database
- Return a JSON response with email and role

Constraints:
- Use Flask Blueprint
- Use SQLAlchemy User model
- Do NOT use JWT yet
- Do NOT add login
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.
```

**Result:**  
The /api/auth/register endpoint was successfully implemented and tested using Insomnia. User records were correctly persisted and verified using DB Browser for SQLite.

---

## Step 16 — User Login Endpoint with JWT (/api/auth/login)

**Goal:**  
Implement user authentication using email and password and issue a JWT access token upon successful login.

**Tool:**  
GitHub Copilot + Flask-JWT-Extended + Flask + SQLAlchemy

**Copilot Prompt Used:**

```
Create a login endpoint for the project
"SNCFT Weekday Booster".

Goal:
- Authenticate a user using email and password
- Return a JWT access token on success

Endpoint:
POST /api/auth/login

Input JSON:
{
  "email": "user@example.com",
  "password": "password123"
}

Behavior:
- Validate input
- Check user existence
- Verify password using User.check_password()
- Generate a JWT access token
- Return token, email, and role

Constraints:
- Use Flask Blueprint
- Use Flask-JWT-Extended
- Do NOT add refresh tokens yet
- Keep the code minimal and academic

Return only valid Python code.
```

**Result:**  
The /api/auth/login endpoint was successfully implemented. JWT tokens are generated and returned, and authentication was validated using Insomnia with both valid and invalid credentials.

## Step 13 — Authentication: Login + JWT Protected Profile Endpoint

**Goal:**  
Implement and validate user authentication for the SNCFT Weekday Booster project by adding a login endpoint that issues a JWT access token and a protected `/me` endpoint that returns the authenticated user's information.

This step ensures that:
- Users can log in with email/password
- A JWT access token is generated
- Protected endpoints can be accessed using the Bearer token (tested with Insomnia)

**Tool:**  
GitHub Copilot + Flask + Flask-JWT-Extended + SQLAlchemy + Insomnia

**Copilot Prompt Used:**
```
Create authentication endpoints for the project "SNCFT Weekday Booster".

Requirements:
- Use Flask Blueprint (auth_bp)
- Use the existing User SQLAlchemy model
- Use Flask-JWT-Extended

Endpoints:

1. POST /api/auth/login
   Input JSON:
   {
     "email": "user@example.com",
     "password": "password123"
   }
   
   Behavior:
   - Validate required fields
   - Check if user exists
   - Verify password using User.check_password()
   - Update last_login
   - Generate a JWT access token with create_access_token
   - Return JSON with:
     - access_token
     - email
     - role

2. GET /api/auth/me
   Behavior:
   - Protect the route with @jwt_required()
   - Extract user identity from the JWT
   - Return authenticated user information (id, email, role)

Constraints:
- Use Flask-JWT-Extended
- Do NOT add refresh tokens
- Do NOT add business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

```
**Result:**  
```
The authentication system is fully functional:
- Users can successfully log in via `POST /api/auth/login`
- A valid JWT access token is returned
- The protected endpoint `GET /api/auth/me` returns the authenticated user's:
  - `id`
  - `email`
  - `role`
- All endpoints were tested successfully using Insomnia with Bearer Token authentication
```
## Step 13 — Admin-Protected Station Creation (JWT + Insomnia)

**Goal:**  
Implement and validate an admin-protected API endpoint allowing the creation of railway stations in the *SNCFT Weekday Booster* project, secured using JWT authentication and tested with Insomnia.

**Tool:**  
GitHub Copilot + Flask + Flask-JWT-Extended + Flask-SQLAlchemy + Insomnia

**Copilot Prompt Used:**

Create a Flask API endpoint for managing stations in the project  
"SNCFT Weekday Booster".

Requirements:
- Use Flask Blueprint
- Endpoint: POST /api/stations
- Protect the endpoint with JWT authentication
- Allow access only to users with role = "admin"
- Read station data from JSON body:
  - name
  - city
  - latitude
  - longitude
- Create a Station SQLAlchemy object
- Save it to the database
- Return the created station as JSON with HTTP 201

Constraints:
- Use flask-jwt-extended (@jwt_required)
- Do NOT add unrelated business logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

**Result:**  
The admin-only `POST /api/stations` endpoint was successfully implemented and tested using Insomnia.  
When authenticated with an admin JWT token, the endpoint returns **201 CREATED** and persists the station in SQLite.  
Access is correctly denied for unauthenticated or non-admin users, validating proper JWT-based role protection.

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

## Step 16 — WeekdayOffer API (Admin endpoints)

Create REST API endpoints for managing WeekdayOffer entities
for the project "SNCFT Weekday Booster".

Context:
- WeekdayOffer is an administrative entity
- Only ADMIN users are allowed to create offers
- Authentication is done via JWT
- User role is stored in JWT claims

Endpoints to create:

1) POST /api/weekday-offers
   - Admin only
   - Input JSON:
     {
       "title": "Midweek Discount",
       "description": "10% off on weekday trains",
       "discount_percentage": 10,
       "valid_from": "2026-01-10T00:00:00",
       "valid_to": "2026-02-10T23:59:59"
     }
   - Create and persist a WeekdayOffer
   - active = true by default
   - Return created object as JSON

2) GET /api/weekday-offers
   - Public (no auth required)
   - Return all active weekday offers

Requirements:
- Use Flask Blueprint
- Import WeekdayOffer SQLAlchemy model
- Use flask-jwt-extended for authentication
- Use get_jwt() to check user role
- Return proper HTTP status codes
- Validate required fields
- Keep the code clean, minimal, and academic

Constraints:
- Do NOT add relationships
- Do NOT add business logic beyond validation
- Do NOT modify models
- Do NOT modify database schema

Return only valid Python code.


## Step 13 — Declare a User Trip (UserTrip API)

**Goal:**  
Allow an authenticated user to declare that they took a train trip, creating a `UserTrip` entry used to trigger weekday incentives.

**Tool:**  
GitHub Copilot + Flask + Flask-JWT-Extended + SQLAlchemy

**Copilot Prompt Used:**

Create a Flask API endpoint to declare a user train trip for the project
"SNCFT Weekday Booster".

Endpoint:
- POST /api/user-trips

Input JSON:
{
  "train_trip_id": "uuid"
}

Behavior:
- Require JWT authentication
- Extract user identity from JWT
- Validate train_trip_id presence
- Verify that the TrainTrip exists
- Create a UserTrip with:
  - user_id from JWT
  - train_trip_id
  - declared_at = now
- Save to database
- Return created UserTrip data

Constraints:
- Use Flask Blueprint
- Use SQLAlchemy models
- Do NOT implement reward logic yet
- Do NOT add admin logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

## Step 14 — Detect Weekday Travel Eligibility

**Goal:**  
Determine whether a declared user trip qualifies as a weekday trip, without triggering rewards yet.

**Tool:**  
GitHub Copilot + Flask + Flask-JWT-Extended + SQLAlchemy

**Copilot Prompt Used:**

Create a Flask API endpoint to check if a declared user trip is a weekday trip
for the project "SNCFT Weekday Booster".

Endpoint:
- GET /api/user-trips/<user_trip_id>/weekday-status

Behavior:
- Require JWT authentication
- Verify UserTrip exists
- Load the associated TrainTrip
- Return:
  - is_weekday
  - train_trip_id
  - user_trip_id

Constraints:
- Do NOT create rewards yet
- Do NOT modify database
- Do NOT add admin logic
- Keep the code clean, minimal, and academic

Return only valid Python code.

## Step 16 — Apply Reward for a Weekday UserTrip

**Goal:**  
Automatically grant a reward when a passenger declares a valid weekday trip.

**Tool:**  
GitHub Copilot + Flask + Flask-JWT-Extended + SQLAlchemy

**Copilot Prompt Used:**

Create the reward application logic for the project  
"SNCFT Weekday Booster".

Goal:
- Grant a reward when a UserTrip is eligible for weekday incentives

Endpoint:
- POST /api/user-trips/<user_trip_id>/apply-reward

Behavior:
- Require JWT authentication
- Load the UserTrip by ID
- Ensure the UserTrip belongs to the authenticated user
- Check that:
  - The related TrainTrip is a weekday trip
  - An active WeekdayOffer exists
- Create a RewardEvent with:
  - user_id
  - incentive_id or weekday_offer_id
  - granted_at = current datetime
- Save the RewardEvent in the database
- Return the created RewardEvent

Constraints:
- Use Flask Blueprint
- Use SQLAlchemy models UserTrip, TrainTrip, WeekdayOffer, RewardEvent
- Do NOT duplicate rewards for the same trip
- Keep business logic clean and readable
- Keep the code academic and well-structured

Return only valid Python code.

**Result:**  
A RewardEvent is automatically created for eligible weekday trips, completing the full incentive workflow of the application.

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

Create a Flask API endpoint for the project "SNCFT Weekday Booster".

Endpoint:

GET /api/reward-events

Behavior:

Require JWT authentication

Extract user_id from JWT (get_jwt_identity)

Query RewardEvent rows for this user_id only

Order by granted_at descending

Return JSON array of reward events with:

id

user_id

incentive_id

granted_at (ISO format)

Constraints:

Use Flask Blueprint with url_prefix="/api/reward-events"

Use SQLAlchemy model RewardEvent

Keep code clean, minimal, academic

Return only valid Python code.

Create a Flask API endpoint for the project
"SNCFT Weekday Booster".

Endpoint:
- GET /api/dashboard/me

Behavior:
- Require JWT authentication
- Extract user_id from JWT
- Load User entity
- Load UserTrip records for this user
- Load related TrainTrip data
- Load RewardEvent records for this user

Compute stats:
- total_trips
- weekday_trips
- rewards_count

Return JSON object containing:
- user (id, email, role)
- stats
- recent_trips (max 5, ordered by declared_at desc)
- rewards (max 5, ordered by granted_at desc)

Constraints:
- Use Flask Blueprint with url_prefix="/api/dashboard"
- Use SQLAlchemy models User, UserTrip, TrainTrip, RewardEvent
- No business logic (read-only)
- Clean, minimal, academic code

Return only valid Python code.


Create a clean HTML login page for the project "SNCFT Weekday Booster".

Requirements:
- Email input
- Password input
- Login button
- Error message placeholder
- Link the file to style.css
- Load app.js at the bottom

Do not include any backend logic.

In app.js, implement the login logic for the frontend.

Behavior:
- Listen to the login form submission
- Send POST request to http://127.0.0.1:5000/api/auth/login
- Body: { email, password }
- If success:
  - Store access_token in localStorage
  - Redirect to dashboard.html
- If error:
  - Display error message in the page

Use fetch API and vanilla JavaScript only.

Create a dashboard HTML page for an authenticated user.

The page should contain:
- Title: "My Dashboard"
- Logout button
- Sections:
  - User information
  - Statistics
  - Recent trips
  - Rewards history

Load app.js at the bottom.
Use semantic HTML.

Extend app.js to load the user dashboard data.

Behavior:
- On dashboard page load:
  - Read JWT token from localStorage
  - If missing, redirect to index.html
- Call GET http://127.0.0.1:5000/api/dashboard/me
- Send Authorization: Bearer <token>

Render:
- User email and role
- Stats:
  - total_trips
  - weekday_trips
  - rewards_count
- List recent trips
- List rewards

If token is invalid, logout automatically.

Use clean and readable JavaScript.

Add a logout function in app.js.

Behavior:
- Remove JWT token from localStorage
- Redirect user to index.html

Bind the function to the Logout button.

Create a minimal and clean CSS style for the frontend.

Rules:
- Simple layout
- Readable fonts
- Spacing between sections
- No animations
- Academic / professional style

Do not overdesign.


Refactor this Flask application to use flask-smorest while keeping the current project structure unchanged.

Constraints:
- Keep the file path backend/app.py
- Keep the existing Config, db, JWT, CORS logic
- Use flask_smorest.Api(app)
- Enable Swagger UI at /swagger-ui/
- Register all existing resources as flask-smorest blueprints (blp)
- Do NOT move files or create new folders

Expected result:
- create_app() factory
- OpenAPI 3.0.3 enabled
- All resources registered via Api.register_blueprint
















