import os

basic_path = os.getenv("BASIC_PATH", "/home/rodmed/RodMed/")
temporary_folder_path = os.getenv("TEMPORARY_FOLDER_PATH", f"{basic_path}temporary_folder/")
flask_sessions_path = os.getenv("FLASK_SESSIONS_PATH", f"{basic_path}flask_sessions/")
api_key = os.getenv("GEMINI_API_KEY")
