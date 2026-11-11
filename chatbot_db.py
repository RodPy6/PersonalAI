import json
import sqlite3
from datetime import datetime
from contextlib import contextmanager


@contextmanager
def get_database():
    connection = sqlite3.connect(f"/home/ego/PersonalAI/PersonalChatbotDataBase", check_same_thread=False)
    cursor = connection.cursor()

    cursor.execute("""PRAGMA foreign_keys=ON;""")

    try:
        yield cursor
    finally:
        connection.commit()
        connection.close()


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



def fetch_past_sessions(user_id):
    with get_database() as cursor:

        cursor.execute("""
        SELECT session_id, session_name, saved_at FROM sessions_history_table WHERE user_id = ?
        """, (user_id, ))

        results = cursor.fetchall()
        if not results:
            return None
        return results


def fetch_users_preferences_for_agent(user_id):
    with get_database() as cursor:

        cursor.execute("""
        SELECT users_name, about_user FROM preferences_table WHERE user_id = ?
        """, (user_id, ))

        results = cursor.fetchone()
        if results is None:
            return None
        return results


def save_preferences(user_id, users_name, about_user):
    with get_database() as cursor:

        cursor.execute("""
        SELECT users_name, about_user FROM preferences_table WHERE user_id = ?
        """, (user_id, ))

        results = cursor.fetchall()

        if not results:
            cursor.execute("""
            INSERT INTO preferences_table (user_id, users_name, about_user)
            VALUES(?, ?, ?)
            """, (user_id, users_name, about_user))

        else:
            cursor.execute("""
            UPDATE preferences_table SET users_name = ?, about_user = ? WHERE user_id = ?
            """, (users_name, about_user, user_id))

    return True


def create_new_session(user_id, session_name):
    saved_at = datetime.now().strftime("%d-%m-%Y %H:%M")
    with get_database() as cursor:

        cursor.execute("""
        INSERT INTO sessions_history_table (user_id, session_name, session_history, saved_at)
        VALUES(?, ?, ?, ?)
        """, (user_id, session_name, "", saved_at))
        session_id = cursor.lastrowid

    return session_id, session_name


def update_session_history(user_id, session_id, session_history):
    session_history = session_history if isinstance(session_history, str) else json.dumps(session_history)
    saved_at = datetime.now().strftime("%d-%m-%Y %H:%M")

    with get_database() as cursor:

        cursor.execute("""
        UPDATE sessions_history_table SET session_history = ?, saved_at = ? WHERE user_id =? AND session_id = ?
        """, (session_history, saved_at, user_id, session_id))

    return True


def fetch_session_history(user_id, session_id):
    with get_database() as cursor:

        cursor.execute("""
        SELECT session_history FROM sessions_history_table WHERE user_id = ? AND session_id = ?
        """, (user_id, session_id))

        results = cursor.fetchone()
    if not results or not results[0]:
        return ""
    try:
        return json.loads(results[0])
    except (json.JSONDecodeError, TypeError):
        return results[0]


def delete_session(user_id, full_session_name):
    with get_database() as cursor:

        cursor.execute("""
        DELETE FROM sessions_history_table WHERE user_id = ? AND session_name = ?
        """, (user_id, full_session_name))

    return True


def fetch_session_name_by_id(user_id, session_id):
    with get_database() as cursor:

        cursor.execute("""
        SELECT session_name FROM sessions_history_table WHERE user_id = ? AND session_id = ?
        """, (user_id, session_id))

        result = cursor.fetchone()

    if not result:
        return None
    return result[0]


def get_max_session_id(user_id):
    with get_database() as cursor:

        cursor.execute("""
        SELECT MAX(session_id) FROM sessions_history_table WHERE user_id = ?
        """, (user_id, ))

        result = cursor.fetchone()

    return result[0] if result is not None and result[0] is not None else 0


def fetch_discussion(user_id, session_id):
    with get_database() as cursor:

        cursor.execute("""
        SELECT session_discussion FROM chat_display_table WHERE user_id = ? AND session_id = ?
        """, (user_id, session_id))

        result = cursor.fetchone()
        if not result:
            return []
        return json.loads(result[0])


def save_or_update_discussion(user_id, session_id, session_discussion):
    chat_exists = fetch_discussion(user_id, session_id)
    session_discussion = session_discussion if isinstance(session_discussion, str) else json.dumps(session_discussion)

    with get_database() as cursor:

        if not chat_exists:
            cursor.execute("""
            INSERT INTO chat_display_table (user_id, session_id, session_discussion)
            VALUES(?, ?, ?)
            """, (user_id, session_id, session_discussion))

        else:
            cursor.execute("""
            UPDATE chat_display_table SET session_discussion = ? WHERE user_id = ? AND session_id = ?
            """, (session_discussion, user_id, session_id))
        return True


def erase_user_data(user_id: int):
    with get_database() as cursor:
        cursor.execute("""
        DELETE FROM preferences_table WHERE user_id = ?
        """, (user_id, ))
        cursor.execute("""
        DELETE FROM sessions_history_table WHERE user_id = ?
        """, (user_id, ))
        cursor.execute("""
        DELETE FROM chat_display_table WHERE user_id = ?
        """, (user_id, ))
        return True