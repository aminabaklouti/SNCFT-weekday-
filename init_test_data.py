#!/usr/bin/env python3
"""
Script d'initialisation des données de test pour SNCFT Weekday Booster
"""
import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:5000/api"
ADMIN_EMAIL = "admin@sncft.tn"
ADMIN_PASSWORD = "admin123"
USER_EMAIL = "user@example.com"
USER_PASSWORD = "user123"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def create_user(email, password, role="passenger"):
    """Créer un utilisateur"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json={"email": email, "password": password, "role": role}
        )
        if response.status_code == 201:
            print(f"✅ Utilisateur créé: {email} ({role})")
            return True
        elif response.status_code == 400 and "already registered" in response.text:
            print(f"ℹ️  Utilisateur existe déjà: {email}")
            return True
        else:
            print(f"❌ Erreur création utilisateur: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def login(email, password):
    """Se connecter et obtenir un token"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Connexion réussie: {email}")
            return data["access_token"]
        else:
            print(f"❌ Erreur connexion: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

def create_station(token, name, city, lat, lon):
    """Créer une gare"""
    try:
        response = requests.post(
            f"{BASE_URL}/stations",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": name,
                "city": city,
                "latitude": lat,
                "longitude": lon
            }
        )
        if response.status_code == 201:
            data = response.json()
            print(f"✅ Gare créée: {name}")
            return data["id"]
        else:
            print(f"❌ Erreur création gare: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

def create_train_trip(token, train_number, departure_time, is_weekday, dep_station, arr_station):
    """Créer un trajet de train"""
    try:
        response = requests.post(
            f"{BASE_URL}/train-trips",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "train_number": train_number,
                "departure_time": departure_time,
                "is_weekday": is_weekday,
                "departure_station_id": dep_station,
                "arrival_station_id": arr_station
            }
        )
        if response.status_code == 201:
            data = response.json()
            print(f"✅ Trajet créé: {train_number}")
            return data["id"]
        else:
            print(f"❌ Erreur création trajet: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

def create_weekday_offer(token, title, description, discount, valid_from, valid_to):
    """Créer une offre weekday"""
    try:
        response = requests.post(
            f"{BASE_URL}/weekday-offers",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": title,
                "description": description,
                "discount_percentage": discount,
                "valid_from": valid_from,
                "valid_to": valid_to
            }
        )
        if response.status_code == 201:
            data = response.json()
            print(f"✅ Offre créée: {title}")
            return data["id"]
        else:
            print(f"❌ Erreur création offre: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

def create_incentive(token, name, condition, reward_type, reward_value):
    """Créer un incentive"""
    try:
        response = requests.post(
            f"{BASE_URL}/incentives",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": name,
                "condition": condition,
                "reward_type": reward_type,
                "reward_value": reward_value
            }
        )
        if response.status_code == 201:
            data = response.json()
            print(f"✅ Incentive créé: {name}")
            return data["id"]
        else:
            print(f"❌ Erreur création incentive: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

def main():
    print("\n🚆 SNCFT Weekday Booster - Initialisation des données de test")
    
    # 1. Créer les utilisateurs
    print_section("1. Création des utilisateurs")
    create_user(ADMIN_EMAIL, ADMIN_PASSWORD, "admin")
    create_user(USER_EMAIL, USER_PASSWORD, "passenger")
    
    # 2. Connexion admin
    print_section("2. Connexion administrateur")
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        print("❌ Impossible de continuer sans token admin")
        return
    
    # 3. Créer les gares
    print_section("3. Création des gares")
    stations = {
        "tunis": create_station(admin_token, "Tunis Ville", "Tunis", 36.8065, 10.1815),
        "sousse": create_station(admin_token, "Sousse Ville", "Sousse", 35.8256, 10.6411),
        "sfax": create_station(admin_token, "Sfax Ville", "Sfax", 34.7406, 10.7603),
        "bizerte": create_station(admin_token, "Bizerte", "Bizerte", 37.2744, 9.8739),
    }
    
    if not all(stations.values()):
        print("⚠️  Certaines gares n'ont pas pu être créées")
    
    # 4. Créer les trajets de train
    print_section("4. Création des trajets de train")
    now = datetime.now()
    
    trips = []
    
    # Trajets en semaine (lundi à vendredi)
    for day_offset in range(7):
        trip_date = now + timedelta(days=day_offset)
        is_weekday = trip_date.weekday() < 5  # 0-4 = lundi à vendredi
        
        # Tunis -> Sousse
        trip_time = trip_date.replace(hour=8, minute=0, second=0, microsecond=0)
        trip_id = create_train_trip(
            admin_token,
            f"TN{100 + day_offset}",
            trip_time.isoformat(),
            is_weekday,
            stations["tunis"],
            stations["sousse"]
        )
        if trip_id:
            trips.append(trip_id)
        
        # Sousse -> Sfax
        trip_time = trip_date.replace(hour=14, minute=30, second=0, microsecond=0)
        trip_id = create_train_trip(
            admin_token,
            f"TN{200 + day_offset}",
            trip_time.isoformat(),
            is_weekday,
            stations["sousse"],
            stations["sfax"]
        )
        if trip_id:
            trips.append(trip_id)
    
    print(f"\n📊 Total trajets créés: {len(trips)}")
    
    # 5. Créer les offres weekday
    print_section("5. Création des offres weekday")
    create_weekday_offer(
        admin_token,
        "Réduction Semaine 10%",
        "Profitez de 10% de réduction sur tous les trajets en semaine",
        10.0,
        "2026-01-01T00:00:00",
        "2026-12-31T23:59:59"
    )
    
    create_weekday_offer(
        admin_token,
        "Offre Spéciale Printemps",
        "15% de réduction pour les voyages entre mars et mai",
        15.0,
        "2026-03-01T00:00:00",
        "2026-05-31T23:59:59"
    )
    
    # 6. Créer les incentives
    print_section("6. Création des incentives")
    create_incentive(
        admin_token,
        "Weekday Bonus",
        "weekday_trip",
        "points",
        10.0
    )
    
    create_incentive(
        admin_token,
        "Early Bird Bonus",
        "morning_trip",
        "points",
        5.0
    )
    
    # Résumé
    print_section("✅ Initialisation terminée")
    print(f"""
Comptes créés:
  Admin: {ADMIN_EMAIL} / {ADMIN_PASSWORD}
  User:  {USER_EMAIL} / {USER_PASSWORD}

Gares créées: {len([s for s in stations.values() if s])}
Trajets créés: {len(trips)}

Vous pouvez maintenant vous connecter sur http://localhost:8080
    """)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Initialisation interrompue par l'utilisateur")
    except Exception as e:
        print(f"\n\n❌ Erreur fatale: {e}")
