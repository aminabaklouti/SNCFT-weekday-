#!/usr/bin/env python3
"""
SNCFT GTFS Auto-Importer (IDEMPOTENT / NO DUPLICATES)

- Downloads SNCFT GTFS (gtfs_all.zip) and imports:
  - stops.txt  -> Stations
  - trips.txt + stop_times.txt + routes.txt + calendar.txt -> TrainTrips
- If download fails, generates a small sample GTFS dataset.
- Avoids duplicates by loading existing Stations and TrainTrips first.

Assumptions about your API:
- POST /api/auth/login -> {access_token: "..."}
- GET  /api/stations -> returns list OR {items:[...]} with fields at least: id,name,city
- POST /api/stations -> creates station
- GET  /api/train-trips -> returns list OR {items:[...]} with fields at least:
    train_number, departure_time, departure_station_id, arrival_station_id
- POST /api/train-trips -> creates train trip
"""

from __future__ import annotations

import csv
import os
import zipfile
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
from typing import Any

import requests


# ---------------- CONFIG ----------------
API_URL = os.getenv("API_URL", "http://localhost:5000/api")
GTFS_URL = os.getenv("GTFS_URL", "https://gps.sncft.com.tn/gps/gtfs_all.zip")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@sncft.tn")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


def norm(s: str) -> str:
    """Normalize text to compare keys (case/extra spaces)."""
    return " ".join((s or "").strip().lower().split())


def as_items(payload: Any) -> list[dict[str, Any]]:
    """Accept either list[...] or {"items":[...]}."""
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("items"), list):
        return payload["items"]
    return []


class SNCFTGTFSImporter:
    def __init__(self) -> None:
        self.token: str | None = None
        self.gtfs_dir: Path | None = None

        self.stats = {"stations": 0, "trips": 0, "skipped": 0, "errors": 0}

        # stop_id -> station_uuid
        self.station_mapping: dict[str, str] = {}

        # Anti-duplicate caches
        # station key -> station_uuid
        self.existing_stations: dict[tuple[str, str], str] = {}
        # trip key
        self.existing_trips: set[tuple[str, str, str, str]] = set()

    # -------------- DOWNLOAD / SAMPLE --------------

    def download_gtfs(self) -> bool:
        print("\n" + "=" * 70)
        print("  DOWNLOADING OFFICIAL SNCFT GTFS DATA")
        print("=" * 70)
        print(f"Source: {GTFS_URL}")

        try:
            self.gtfs_dir = Path(tempfile.mkdtemp(prefix="sncft_gtfs_"))
            print(f"Temp directory: {self.gtfs_dir}")

            print("\n📥 Downloading GTFS archive...")
            resp = requests.get(GTFS_URL, timeout=30)
            resp.raise_for_status()

            zip_path = self.gtfs_dir / "gtfs_all.zip"
            zip_path.write_bytes(resp.content)

            print(f"✅ Downloaded: {zip_path.stat().st_size / 1024:.2f} KB")

            print("\n📦 Extracting archive...")
            with zipfile.ZipFile(zip_path, "r") as z:
                z.extractall(self.gtfs_dir)

            files = list(self.gtfs_dir.glob("*.txt"))
            print(f"✅ Extracted {len(files)} files:")
            for f in files:
                print(f"   - {f.name}")

            return True

        except requests.exceptions.RequestException as e:
            print(f"❌ Download error: {e}")
            print("\n⚠️  Fallback: creating sample GTFS data...")
            return self.create_sample_gtfs()
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

    def create_sample_gtfs(self) -> bool:
        self.gtfs_dir = Path(tempfile.mkdtemp(prefix="sncft_gtfs_sample_"))

        stops_data = [
            ["stop_id", "stop_name", "stop_lat", "stop_lon"],
            ["TUN001", "Tunis Ville", "36.8065", "10.1815"],
            ["TUN002", "Tunis Marine", "36.7989", "10.1793"],
            ["SOU001", "Sousse Ville", "35.8256", "10.6411"],
            ["SFX001", "Sfax Ville", "34.7406", "10.7603"],
            ["BIZ001", "Bizerte", "37.2744", "9.8739"],
        ]
        (self.gtfs_dir / "stops.txt").write_text("", encoding="utf-8")
        with open(self.gtfs_dir / "stops.txt", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(stops_data)

        routes_data = [
            ["route_id", "route_short_name", "route_long_name", "route_type"],
            ["R01", "301", "Tunis - Sousse", "2"],
            ["R02", "201", "Tunis - Bizerte", "2"],
        ]
        with open(self.gtfs_dir / "routes.txt", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(routes_data)

        trips_data = [
            ["trip_id", "route_id", "service_id"],
            ["T001", "R01", "WD"],
            ["T002", "R02", "WD"],
        ]
        with open(self.gtfs_dir / "trips.txt", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(trips_data)

        stop_times_data = [
            ["trip_id", "stop_id", "arrival_time", "departure_time", "stop_sequence"],
            ["T001", "TUN001", "06:00:00", "06:00:00", "1"],
            ["T001", "SOU001", "08:30:00", "08:30:00", "2"],
            ["T002", "TUN001", "07:00:00", "07:00:00", "1"],
            ["T002", "BIZ001", "09:00:00", "09:00:00", "2"],
        ]
        with open(self.gtfs_dir / "stop_times.txt", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(stop_times_data)

        calendar_data = [
            [
                "service_id",
                "monday",
                "tuesday",
                "wednesday",
                "thursday",
                "friday",
                "saturday",
                "sunday",
                "start_date",
                "end_date",
            ],
            ["WD", "1", "1", "1", "1", "1", "0", "0", "20260101", "20261231"],
            ["WE", "0", "0", "0", "0", "0", "1", "1", "20260101", "20261231"],
        ]
        with open(self.gtfs_dir / "calendar.txt", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(calendar_data)

        print("✅ Sample GTFS data created")
        return True

    # -------------- API / IO HELPERS --------------

    def load_csv(self, filename: str) -> list[dict[str, str]]:
        if not self.gtfs_dir:
            return []
        path = self.gtfs_dir / filename
        if not path.exists():
            print(f"⚠️  File not found: {filename}")
            return []
        with path.open(encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def login(self) -> bool:
        print("\n🔐 Logging in as admin...")
        try:
            resp = requests.post(
                f"{API_URL}/auth/login",
                json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
                timeout=10,
            )
            if resp.status_code == 200:
                self.token = resp.json().get("access_token")
                print("✅ Login successful")
                return True
            print(f"❌ Login failed: {resp.status_code} - {resp.text}")
            return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

    def api_call(self, endpoint: str, method: str = "GET", data: dict | None = None):
        url = f"{API_URL}{endpoint}"
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        try:
            if method == "GET":
                return requests.get(url, headers=headers, timeout=20)
            if method == "POST":
                return requests.post(url, json=data, headers=headers, timeout=20)
            raise ValueError(f"Unsupported method: {method}")
        except Exception as e:
            print(f"❌ API Error: {e}")
            return None

    def fetch_existing(self) -> None:
        """Load existing stations and trips to prevent duplicates."""
        print("\n" + "=" * 70)
        print("  LOADING EXISTING DATA (ANTI-DUPLICATES)")
        print("=" * 70)

        # Stations
        resp = self.api_call("/stations", "GET")
        if resp and resp.status_code == 200:
            try:
                stations = as_items(resp.json())
                for s in stations:
                    sid = str(s.get("id", "")).strip()
                    name = norm(str(s.get("name", "")))
                    city = norm(str(s.get("city", "")))
                    if sid and name and city:
                        self.existing_stations[(name, city)] = sid
                print(f"✅ Existing stations loaded: {len(self.existing_stations)}")
            except Exception:
                print("⚠️  Could not parse stations response (duplicates may happen)")
        else:
            print("⚠️  Could not fetch stations (duplicates may happen)")

        # Trips
        resp = self.api_call("/train-trips", "GET")
        if resp and resp.status_code == 200:
            try:
                trips = as_items(resp.json())
                for t in trips:
                    tn = norm(str(t.get("train_number", "")))
                    dt = str(t.get("departure_time", "")).strip()
                    dep = str(t.get("departure_station_id", "")).strip()
                    arr = str(t.get("arrival_station_id", "")).strip()
                    if tn and dt and dep and arr:
                        self.existing_trips.add((tn, dt, dep, arr))
                print(f"✅ Existing trips loaded: {len(self.existing_trips)}")
            except Exception:
                print("⚠️  Could not parse train-trips response (duplicates may happen)")
        else:
            print("⚠️  Could not fetch train-trips (duplicates may happen)")

    # -------------- IMPORT STOPS --------------

    def import_stops(self) -> None:
        print("\n" + "=" * 70)
        print("  IMPORTING GTFS STOPS AS STATIONS")
        print("=" * 70)

        stops = self.load_csv("stops.txt")
        if not stops:
            print("⚠️  No stops found")
            return

        print(f"Found {len(stops)} stops")

        for i, stop in enumerate(stops, 1):
            stop_id = (stop.get("stop_id") or "").strip()
            stop_name = (stop.get("stop_name") or "").strip()
            stop_lat = (stop.get("stop_lat") or "").strip()
            stop_lon = (stop.get("stop_lon") or "").strip()

            if not all([stop_id, stop_name, stop_lat, stop_lon]):
                self.stats["skipped"] += 1
                continue

            city = stop_name.split()[0] if stop_name.split() else "Unknown"
            key = (norm(stop_name), norm(city))

            # Already exists -> reuse ID
            if key in self.existing_stations:
                self.station_mapping[stop_id] = self.existing_stations[key]
                self.stats["skipped"] += 1
                continue

            payload = {
                "name": stop_name,
                "city": city,
                "latitude": float(stop_lat),
                "longitude": float(stop_lon),
            }

            resp = self.api_call("/stations", "POST", payload)
            if resp and resp.status_code == 201:
                sid = resp.json().get("id")
                if sid:
                    self.station_mapping[stop_id] = sid
                    self.existing_stations[key] = sid
                    self.stats["stations"] += 1
                print(f"  [{i}/{len(stops)}] ✅ {stop_name}")
            else:
                self.stats["errors"] += 1
                if resp:
                    print(f"  [{i}/{len(stops)}] ❌ {stop_name}: {resp.text[:120]}")

        print(f"\n📊 Stations created: {self.stats['stations']}")
        print(f"⏭️  Stations skipped (already exist): {sum(1 for _ in self.station_mapping) - self.stats['stations']}")

    # -------------- IMPORT TRIPS --------------

    def import_trips(self, limit: int = 100) -> None:
        print("\n" + "=" * 70)
        print("  IMPORTING GTFS TRIPS AS TRAIN TRIPS (NO DUPLICATES)")
        print("=" * 70)

        routes = {r["route_id"]: r for r in self.load_csv("routes.txt") if r.get("route_id")}
        trips = self.load_csv("trips.txt")
        stop_times = self.load_csv("stop_times.txt")
        calendar = {c["service_id"]: c for c in self.load_csv("calendar.txt") if c.get("service_id")}

        if not trips or not stop_times:
            print("⚠️  No trips or stop_times found")
            return

        # group stop_times by trip_id
        stop_times_by_trip: dict[str, list[dict[str, str]]] = {}
        for st in stop_times:
            tid = st.get("trip_id")
            if tid:
                stop_times_by_trip.setdefault(tid, []).append(st)

        base_date = datetime.now()
        print(f"Found {len(trips)} trips, importing up to {limit}...")

        imported = 0
        for i, trip in enumerate(trips, 1):
            if imported >= limit:
                break

            trip_id = (trip.get("trip_id") or "").strip()
            route_id = (trip.get("route_id") or "").strip()
            service_id = (trip.get("service_id") or "").strip()

            if not trip_id or not route_id or not service_id:
                self.stats["skipped"] += 1
                continue

            route = routes.get(route_id, {})
            train_number = (route.get("route_short_name") or trip_id)[:50]

            trip_stop_times = stop_times_by_trip.get(trip_id, [])
            if len(trip_stop_times) < 2:
                self.stats["skipped"] += 1
                continue

            # sort by stop_sequence
            try:
                trip_stop_times.sort(key=lambda x: int((x.get("stop_sequence") or "0")))
            except Exception:
                self.stats["skipped"] += 1
                continue

            first_stop = trip_stop_times[0]
            last_stop = trip_stop_times[-1]

            dep_stop_id = (first_stop.get("stop_id") or "").strip()
            arr_stop_id = (last_stop.get("stop_id") or "").strip()
            if not dep_stop_id or not arr_stop_id:
                self.stats["skipped"] += 1
                continue

            # Must exist in mapping (either created or reused)
            dep_station_uuid = self.station_mapping.get(dep_stop_id)
            arr_station_uuid = self.station_mapping.get(arr_stop_id)
            if not dep_station_uuid or not arr_station_uuid:
                self.stats["skipped"] += 1
                continue

            cal = calendar.get(service_id, {})
            is_weekday = any(cal.get(day, "0") == "1" for day in ["monday", "tuesday", "wednesday", "thursday", "friday"])

            # departure time
            departure_time_str = (first_stop.get("departure_time") or "08:00:00").strip()
            try:
                hour, minute, second = map(int, departure_time_str.split(":"))
                hour = hour % 24  # handle >24
                departure_dt = base_date.replace(hour=hour, minute=minute, second=second, microsecond=0)
            except Exception:
                self.stats["errors"] += 1
                continue

            departure_iso = departure_dt.isoformat()

            trip_key = (
                norm(train_number),
                departure_iso,
                dep_station_uuid,
                arr_station_uuid,
            )

            # Avoid duplicate trip
            if trip_key in self.existing_trips:
                self.stats["skipped"] += 1
                continue

            payload = {
                "train_number": train_number,
                "departure_time": departure_iso,
                "is_weekday": is_weekday,
                "departure_station_id": dep_station_uuid,
                "arrival_station_id": arr_station_uuid,
            }

            resp = self.api_call("/train-trips", "POST", payload)
            if resp and resp.status_code == 201:
                self.existing_trips.add(trip_key)
                self.stats["trips"] += 1
                imported += 1
                print(f"  [{i}/{len(trips)}] ✅ {train_number} ({'WD' if is_weekday else 'WE'}) {departure_time_str}")
            else:
                self.stats["errors"] += 1
                if resp:
                    print(f"  [{i}/{len(trips)}] ❌ {train_number}: {resp.text[:120]}")

        print(f"\n📊 Trips created: {self.stats['trips']}")
        print(f"⏭️  Skipped (missing data or duplicates): {self.stats['skipped']}")
        print(f"❌ Errors: {self.stats['errors']}")

    # -------------- CLEANUP / RUN --------------

    def cleanup(self) -> None:
        if self.gtfs_dir and self.gtfs_dir.exists():
            try:
                shutil.rmtree(self.gtfs_dir)
                print("\n🧹 Cleaned up temporary files")
            except Exception as e:
                print(f"⚠️  Could not clean up: {e}")

    def run(self) -> bool:
        print("\n🚆 SNCFT OFFICIAL GTFS IMPORTER (NO DUPLICATES)")
        print("=" * 70)

        try:
            if not self.download_gtfs():
                print("\n❌ Failed to get GTFS data")
                return False

            if not self.login():
                print("\n❌ Failed to login")
                return False

            # Important: load existing data before creating anything
            self.fetch_existing()

            self.import_stops()
            self.import_trips(limit=100)

            print("\n" + "=" * 70)
            print("  IMPORT SUMMARY")
            print("=" * 70)
            print(f"✅ Stations created: {self.stats['stations']}")
            print(f"✅ Trips created: {self.stats['trips']}")
            print(f"⏭️  Skipped: {self.stats['skipped']}")
            print(f"❌ Errors: {self.stats['errors']}")
            print("\nFrontend: http://localhost:3000")
            print("Backend : http://localhost:5000")

            return True
        finally:
            self.cleanup()


def main() -> None:
    print("\n" + "=" * 70)
    print("  SNCFT WEEKDAY BOOSTER - OFFICIAL GTFS IMPORT (NO DUPLICATES)")
    print("=" * 70)

    importer = SNCFTGTFSImporter()
    ok = importer.run()

    if not ok:
        print("\n❌ Import failed. Check logs above.")
        print("\nTroubleshooting:")
        print("  1) Backend reachable: http://localhost:5000/api")
        print("  2) Admin user exists and password is correct")
        print("  3) Docker containers are running")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Import interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
