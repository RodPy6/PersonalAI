import os


SUMMARISER = "0ZTEDSfqkK9DzSfnl1umqM0Lk5jamDElztzka87CFqY"

AI_MODEL = os.environ.get("AI_MODEL")

FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
SESSION_COOKIE_DOMAIN = os.getenv("SESSION_COOKIE_DOMAIN")

CENTRAL_DB_HOST = os.environ.get("CENTRAL_DB_HOST")
DB_USER = os.environ.get("DB_USER")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
CENTRAL_DB_NAME = os.environ.get("CENTRAL_DB_NAME")
