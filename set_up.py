from chatbot_db import get_database


def create_database():

    with get_database() as cursor:

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS preferences_table(
        
        user_id                     INTEGER,
        users_name                  TEXT,
        about_user                  TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions_history_table(
        
        user_id                 INTEGER,
        session_id              INTEGER PRIMARY KEY AUTOINCREMENT,
        session_name            TEXT,
        session_history         TEXT,
        saved_at                TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_display_table(
        
        user_id                 INTEGER,
        id                      INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id              INTEGER,
        session_discussion      TEXT,
        
        FOREIGN KEY(session_id) REFERENCES sessions_history_table(session_id) ON DELETE CASCADE
        )
        """)
        return True


if __name__ == "__main__":
    create_database()
