import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHATBOT_DB_PATH = os.environ.get("CHATBOT_DB_PATH", os.path.join(BASE_DIR, "PersonalChatbotDataBase"))

# Database Credentials
CENTRAL_DB_HOST = os.environ["CENTRAL_DB_HOST"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
CENTRAL_DB_NAME = os.environ["CENTRAL_DB_NAME"]

# Random summarizer flag for the agent
SUMMARISER = "0ZTEDSfqkK9DzSfnl1umqM0Lk5jamDElztzka87CFqY"

# Model
AI_MODEL = os.environ["AI_MODEL"]
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")

# Flask
FLASK_SECRET_KEY = os.environ["FLASK_SECRET_KEY"]
SESSION_COOKIE_DOMAIN = os.environ["SESSION_COOKIE_DOMAIN"]
FLASK_HOST = os.environ.get("FLASK_HOST", "0.0.0.0")
