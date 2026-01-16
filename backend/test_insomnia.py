# SNCFT Weekday Booster — Insomnia test scenarios
#
# Usage notes:
# - Base URL: http://localhost:5000 (use an Insomnia environment variable like {{ base_url }})
# - For requests requiring authentication set the header: Authorization: Bearer {{token}}
# - A test admin account is assumed to exist (email: admin@example.com, password: adminpass).
#   If not present, create directly in DB or adjust tests accordingly.
# - After successful login, capture `access_token` from response and set it to
#   an environment variable (e.g. {{ user_token }} or {{ admin_token }}).

INSOMNIA_TESTS = [
    {
        "name": "Register User",
        "method": "POST",
        "url": "{{ base_url }}/api/auth/register",
        "headers": {"Content-Type": "application/json"},
        "body": {"email": "alice@example.com", "password": "pass123"},
        "expected_status": 201,
        "notes": "Creates a passenger account; response includes email and role."
    },

    {
        "name": "Login User",
        "method": "POST",
        "url": "{{ base_url }}/api/auth/login",
        "headers": {"Content-Type": "application/json"},
        "body": {"email": "alice@example.com", "password": "pass123"},
        "expected_status": 200,
        "notes": "Response contains access_token (save to {{ user_token }})."
    },

    {
        "name": "Create Station (admin)",
        "method": "POST",
        "url": "{{ base_url }}/api/stations",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer {{ admin_token }}"},
        "body": {"name": "Central Station", "city": "Centerville", "latitude": 48.8566, "longitude": 2.3522},
        "expected_status": 201,
        "notes": "Requires admin token; response includes created station id (save to {{ station_id }})."
    },

    {
        "name": "Create Train Trip (admin)",
        "method": "POST",
        "url": "{{ base_url }}/api/train-trips",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer {{ admin_token }}"},
        "body": {
            "train_number": "A123",
            "departure_time": "2026-01-08T08:00:00Z",
            "is_weekday": True,
            "departure_station_id": "{{ station_id }}",
            "arrival_station_id": "{{ station_id }}"
        },
        "expected_status": 201,
        "notes": "Create a weekday train; response includes train_trip id (save to {{ train_trip_id }})."
    },

    {
        "name": "Declare User Trip",
        "method": "POST",
        "url": "{{ base_url }}/api/user-trips",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer {{ user_token }}"},
        "body": {"train_trip_id": "{{ train_trip_id }}"},
        "expected_status": 201,
        "notes": "User declares a trip; response includes user_trip id (save to {{ user_trip_id }})."
    },

    {
        "name": "Apply Reward to User Trip",
        "method": "POST",
        "url": "{{ base_url }}/api/user-trips/{{ user_trip_id }}/apply-reward",
        "headers": {"Authorization": "Bearer {{ user_token }}"},
        "body": None,
        "expected_status": 201,
        "notes": "Grants a RewardEvent when eligible. If no incentive/offer exists, the expected status may be 400 — ensure an active WeekdayOffer and Incentive exist (create via admin or DB if needed)."
    },

    {
        "name": "Get Dashboard",
        "method": "GET",
        "url": "{{ base_url }}/api/dashboard/me",
        "headers": {"Authorization": "Bearer {{ user_token }}"},
        "body": None,
        "expected_status": 200,
        "notes": "Returns compact dashboard with stats, recent trips and rewards."
    },

    {
        "name": "Get Reward Events",
        "method": "GET",
        "url": "{{ base_url }}/api/reward-events",
        "headers": {"Authorization": "Bearer {{ user_token }}"},
        "body": None,
        "expected_status": 200,
        "notes": "Returns list of reward events for the authenticated user."
    }
]

# Optional helper: Admin login (if admin not pre-seeded)
# POST {{ base_url }}/api/auth/login
# Body: {"email": "admin@example.com", "password": "adminpass"}
# Expected: 200 (save access_token to {{ admin_token }})

