import os

basic_path = os.getenv("BASIC_PATH")
temporary_folder_path = os.getenv("TEMPORARY_FOLDER_PATH", f"{basic_path}temporary_folder/")
flask_sessions_path = os.getenv("FLASK_SESSIONS_PATH", f"{basic_path}flask_sessions/")
api_key = os.getenv("GEMINI_API_KEY")

FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
SESSION_COOKIE_DOMAIN = ".nikiforos.vip"

CENTRAL_DB_HOST = os.environ.get("CENTRAL_DB_HOST")
CENTRAL_DB_USER = os.environ.get("CENTRAL_DB_USER")
CENTRAL_DB_PASSWORD = os.environ.get("CENTRAL_DB_PASSWORD")
CENTRAL_DB_NAME = os.environ.get("CENTRAL_DB_NAME")
