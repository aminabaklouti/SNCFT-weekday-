#!/usr/bin/env python3
"""
Test data initialization script for SNCFT Weekday Booster (IDEMPOTENT).
Creates demo users, stations, train trips, weekday offers, and incentives via the API.
If items already exist, it reuses them to avoid duplicates.
"""
from __future__ import annotations

import os
import requests
from datetime import datetime, timedelta
from typing import Any

# Configuration
BASE_URL = os.getenv("BASE_URL", "http://localhost:5000/api")

ADMIN_EMAIL = "admin@sncft.tn"
ADMIN_PASSWORD = "admin123"
USER_EMAIL = "user@example.com"
USER_PASSWORD = "user123"


def print_section(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def api_get(path: str, token: str | None = None) -> tuple[int, Any]:
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.get(f"{BASE_URL}{path}", headers=headers, timeout=15)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, r.text


def api_post(path: str, payload: dict[str, Any], token: str | None = None) -> tuple[int, Any]:
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.post(f"{BASE_URL}{path}", json=payload, headers=headers, timeout=15)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, r.text


def create_user(email: str, password: str, role: str = "passenger") -> bool:
    """Create a user account (already handled by backend)."""
    try:
        status, data = api_post(
            "/auth/register",
            {"email": email, "password": password, "role": role},
            token=None,
        )
        if status == 201:
            print(f"✅ User created: {email} ({role})")
            return True
        if status == 400 and isinstance(data, str) and "already registered" in data.lower():
            print(f"ℹ️  User already exists: {email}")
            return True

        print(f"❌ User creation error: {status} - {data}")
        return False
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False


def login(email: str, password: str) -> str | None:
    """Login and return an access token."""
    try:
        status, data = api_post("/auth/login", {"email": email, "password": password})
        if status == 200 and isinstance(data, dict):
            print(f"✅ Login success: {email}")
            return data.get("access_token")
        print(f"❌ Login error: {status} - {data}")
        return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None


def find_station_id(token: str, name: str, city: str) -> str | None:
    status, data = api_get("/stations", token)
    if status == 200 and isinstance(data, list):
        for s in data:
            if (s.get("name") == name) and (s.get("city") == city):
                return s.get("id")
    return None


def create_station(token: str, name: str, city: str, lat: float, lon: float) -> str | None:
    """Create station if not exists (by name+city)."""
    existing = find_station_id(token, name, city)
    if existing:
        print(f"ℹ️  Station already exists: {name}")
        return existing

    status, data = api_post(
        "/stations",
        {"name": name, "city": city, "latitude": lat, "longitude": lon},
        token=token,
    )
    if status == 201 and isinstance(data, dict):
        print(f"✅ Station created: {name}")
        return data.get("id")

    print(f"❌ Station creation error: {status} - {data}")
    return None


def find_offer_id(token: str, title: str, valid_from: str, valid_to: str) -> str | None:
    status, data = api_get("/weekday-offers", token)
    if status == 200 and isinstance(data, list):
        for o in data:
            if o.get("title") == title and o.get("valid_from") == valid_from and o.get("valid_to") == valid_to:
                return o.get("id")
    return None


def create_weekday_offer(
    token: str,
    title: str,
    description: str,
    discount: float,
    valid_from: str,
    valid_to: str,
) -> str | None:
    """Create weekday offer if not exists (by title+valid_from+valid_to)."""
    existing = find_offer_id(token, title, valid_from, valid_to)
    if existing:
        print(f"ℹ️  Offer already exists: {title}")
        return existing

    status, data = api_post(
        "/weekday-offers",
        {
            "title": title,
            "description": description,
            "discount_percentage": discount,
            "valid_from": valid_from,
            "valid_to": valid_to,
        },
        token=token,
    )
    if status == 201 and isinstance(data, dict):
        print(f"✅ Offer created: {title}")
        return data.get("id")

    print(f"❌ Offer creation error: {status} - {data}")
    return None


def find_incentive_id(token: str, name: str, condition: str) -> str | None:
    status, data = api_get("/incentives", token)
    if status == 200 and isinstance(data, list):
        for i in data:
            if i.get("name") == name and i.get("condition") == condition:
                return i.get("id")
    return None


def create_incentive(token: str, name: str, condition: str, reward_type: str, reward_value: float) -> str | None:
    """Create incentive if not exists (by name+condition)."""
    existing = find_incentive_id(token, name, condition)
    if existing:
        print(f"ℹ️  Incentive already exists: {name}")
        return existing

    status, data = api_post(
        "/incentives",
        {"name": name, "condition": condition, "reward_type": reward_type, "reward_value": reward_value},
        token=token,
    )
    if status == 201 and isinstance(data, dict):
        print(f"✅ Incentive created: {name}")
        return data.get("id")

    print(f"❌ Incentive creation error: {status} - {data}")
    return None


def find_trip_id(token: str, train_number: str, departure_time_iso: str) -> str | None:
    status, data = api_get("/train-trips", token)
    if status == 200 and isinstance(data, list):
        for t in data:
            if t.get("train_number") == train_number and t.get("departure_time") == departure_time_iso:
                return t.get("id")
    return None


def create_train_trip(
    token: str,
    train_number: str,
    departure_time_iso: str,
    is_weekday: bool,
    dep_station: str,
    arr_station: str,
) -> str | None:
    """Create train trip if not exists (by train_number+departure_time)."""
    existing = find_trip_id(token, train_number, departure_time_iso)
    if existing:
        print(f"ℹ️  Trip already exists: {train_number} @ {departure_time_iso}")
        return existing

    status, data = api_post(
        "/train-trips",
        {
            "train_number": train_number,
            "departure_time": departure_time_iso,
            "is_weekday": is_weekday,
            "departure_station_id": dep_station,
            "arrival_station_id": arr_station,
        },
        token=token,
    )
    if status == 201 and isinstance(data, dict):
        print(f"✅ Train trip created: {train_number}")
        return data.get("id")

    print(f"❌ Train trip creation error: {status} - {data}")
    return None


def main() -> None:
    print(f"\n🚆 SNCFT Weekday Booster - Test Data Initialization")
    print(f"BASE_URL = {BASE_URL}")

    # 1) Create users
    print_section("1) Creating users")
    create_user(ADMIN_EMAIL, ADMIN_PASSWORD, "admin")
    create_user(USER_EMAIL, USER_PASSWORD, "passenger")

    # 2) Admin login
    print_section("2) Admin login")
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        print("❌ Cannot continue without an admin token")
        return

    # 3) Create stations
    print_section("3) Creating stations")
    stations = {
        "tunis": create_station(admin_token, "Tunis Ville", "Tunis", 36.8065, 10.1815),
        "sousse": create_station(admin_token, "Sousse Ville", "Sousse", 35.8256, 10.6411),
        "sfax": create_station(admin_token, "Sfax Ville", "Sfax", 34.7406, 10.7603),
        "bizerte": create_station(admin_token, "Bizerte", "Bizerte", 37.2744, 9.8739),
    }

    if not all(stations.values()):
        print("⚠️  Some stations could not be created (check logs above)")
        return

    # 4) Create train trips (7 days)
    print_section("4) Creating train trips")
    now = datetime.now()
    trips: list[str] = []

    for day_offset in range(7):
        trip_date = now + timedelta(days=day_offset)
        is_weekday = trip_date.weekday() < 5  # 0-4 = Mon-Fri

        # Tunis -> Sousse (08:00)
        dt1 = trip_date.replace(hour=8, minute=0, second=0, microsecond=0).isoformat()
        trip_id = create_train_trip(
            admin_token,
            f"TN{100 + day_offset}",
            dt1,
            is_weekday,
            stations["tunis"],
            stations["sousse"],
        )
        if trip_id:
            trips.append(trip_id)

        # Sousse -> Sfax (14:30)
        dt2 = trip_date.replace(hour=14, minute=30, second=0, microsecond=0).isoformat()
        trip_id = create_train_trip(
            admin_token,
            f"TN{200 + day_offset}",
            dt2,
            is_weekday,
            stations["sousse"],
            stations["sfax"],
        )
        if trip_id:
            trips.append(trip_id)

    print(f"\n📊 Total trips ensured: {len(trips)}")

    # 5) Create weekday offers
    print_section("5) Creating weekday offers")
    create_weekday_offer(
        admin_token,
        "Weekday Discount 10%",
        "Enjoy 10% off on all weekday trips",
        10.0,
        "2026-01-01T00:00:00",
        "2026-12-31T23:59:59",
    )
    create_weekday_offer(
        admin_token,
        "Spring Special Offer",
        "15% off for trips between March and May",
        15.0,
        "2026-03-01T00:00:00",
        "2026-05-31T23:59:59",
    )

    # 6) Create incentives
    print_section("6) Creating incentives")
    create_incentive(admin_token, "Weekday Bonus", "weekday_trip", "points", 10.0)
    create_incentive(admin_token, "Early Bird Bonus", "morning_trip", "points", 5.0)

    # Summary
    print_section("✅ Initialization completed")
    print(f"""
Accounts:
  Admin: {ADMIN_EMAIL} / {ADMIN_PASSWORD}
  User:  {USER_EMAIL} / {USER_PASSWORD}

Stations ensured: {len([s for s in stations.values() if s])}
Trips ensured:    {len(trips)}

You can now log in at http://localhost:8080
""")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Initialization interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
