import os
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_smorest import Api

# ✅ CRÉER LE DOSSIER INSTANCE DÈS LE DÉBUT
os.makedirs('instance', exist_ok=True)
print(f"[INIT] Instance directory created/verified")

from scripts.config import Config
from scripts.db import db

from resources.auth import blp as auth_blp
from resources.stations import blp as stations_blp
from resources.train_trips import blp as train_trips_blp
from resources.weekday_offer import blp as weekday_offers_blp
from resources.user_trip import blp as user_trips_blp
from resources.incentives import blp as incentives_blp
from resources.reward_event import blp as reward_events_blp
from resources.dashboard import blp as dashboard_blp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # --- Extensions ---
    db.init_app(app)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # --- API / OpenAPI ---
    api = Api(app)

    api.register_blueprint(auth_blp)
    api.register_blueprint(stations_blp)
    api.register_blueprint(train_trips_blp)
    api.register_blueprint(weekday_offers_blp)
    api.register_blueprint(user_trips_blp)
    api.register_blueprint(incentives_blp)
    api.register_blueprint(reward_events_blp)
    api.register_blueprint(dashboard_blp)

       # ✅ AJOUTER CE DEBUG
    print("\n[DEBUG] Registered routes:")
    for rule in app.url_map.iter_rules():
        print(f"  {rule.rule} -> {rule.endpoint} [{', '.join(rule.methods)}]")
    print()

    # --- Marshmallow validation errors ---
    from marshmallow import ValidationError

    @app.errorhandler(ValidationError)
    def handle_marshmallow_validation(error):
        msgs = error.messages
        if isinstance(msgs, dict):
            parts = []
            for field, val in msgs.items():
                if isinstance(val, (list, tuple)):
                    parts.append(f"{field}: {', '.join(map(str, val))}")
                else:
                    parts.append(f"{field}: {val}")
            text = "; ".join(parts)
        else:
            text = str(msgs)

        return jsonify({"msg": f"Validation error: {text}"}), 400

    # --- Health check ---
    @app.route("/health")
    def health_check():
        return jsonify({"status": "ok"})

    return app


if __name__ == "__main__":
    app = create_app()
    
    # --- DB (dev only) ---
    with app.app_context():
        db.create_all()
        print("✅ Database tables created!")
    
    app.run(host="0.0.0.0", port=5000, debug=True)