import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Détecter si on est dans Docker
IN_DOCKER = os.path.exists('/.dockerenv')

if IN_DOCKER:
    # Dans Docker, créer le dossier et utiliser un chemin simple
    os.makedirs('/app/instance', exist_ok=True)
    SQLALCHEMY_DATABASE_URI = "sqlite:////app/instance/data.db"  # ✅ 4 slashes pour chemin absolu
    print(f"[CONFIG] Docker mode - Instance dir created")
else:
    # En local, utiliser un chemin absolu
    BASE_DIR = Path(__file__).resolve().parent.parent
    INSTANCE_DIR = BASE_DIR / "instance"
    DB_FILE = INSTANCE_DIR / "data.db"
    INSTANCE_DIR.mkdir(exist_ok=True)
    db_path_str = str(DB_FILE).replace("\\", "/")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path_str}"

class Config:
    PROPAGATE_EXCEPTIONS = True

    API_TITLE = "SNCFT Weekday Booster API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_SWAGGER_UI_PATH = "/swagger-ui/"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@4/"

    SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "sncft-weekday-dev-secret-2026")
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

# Debug
env_type = "DOCKER" if IN_DOCKER else "LOCAL"
print(f"[CONFIG] Environment: {env_type}")
print(f"[CONFIG] Database URI: {Config.SQLALCHEMY_DATABASE_URI}")