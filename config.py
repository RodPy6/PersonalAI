import os


# APP HOST
FLASK_HOST = os.environ.get("FLASK_HOST", "0.0.0.0")

SUMMARISER = "0ZTEDSfqkK9DzSfnl1umqM0Lk5jamDElztzka87CFqY"

AI_MODEL = os.environ["AI_MODEL"]

FLASK_SECRET_KEY = os.environ["FLASK_SECRET_KEY"]
SESSION_COOKIE_DOMAIN = os.environ["SESSION_COOKIE_DOMAIN"]

CENTRAL_DB_HOST = os.environ["CENTRAL_DB_HOST"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
CENTRAL_DB_NAME = os.environ["CENTRAL_DB_NAME"]
