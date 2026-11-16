import chatbot_db
import ai_guidlines
from google import genai
from config import GEMINI_API_KEY
from google.genai import types


def get_connection_to_api():
    try:
        client = genai.Client(GEMINI_API_KEY)
        client.models.generate_content(model="gemini-2.5-flash", contents="test")
    except Exception as e:
        print(f"Error: {e}")
        if "API key" in str(e) or "permission" in str(e).lower():
            return None
        return 69
    else:
        return True


def set_up_agent():
    client = genai.Client(api_key=GEMINI_API_KEY)
    return client


def start_session(client):
    return client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(),
    )


def send_message_to_agent(rules, chat, users_message):
    final_message = f"NOMOI:\n{rules}\n\nΜΗΝΥΜΑ ΧΡΗΣΤΗ:\n{users_message}"
    response = chat.send_message(final_message)
    return response if response and response.text else ""


def summarise_session_history(user_id, session_id, chat):
    whole_conversation = chatbot_db.fetch_discussion(user_id, session_id)
    last_messages = whole_conversation[-10:]
    session_history = chatbot_db.fetch_session_history(user_id, session_id)
    summariser_rules = ai_guidlines.final_rules_for_specific_response(user_id, session_id, "summariser")
    response = chat.send_message(
        f"ΟΔΗΓΙΕΣ:\n{summariser_rules}\n\n"
        f"ΤΡΕΧΟΝ ΙΣΤΟΡΙΚΟ ΣΥΝΕΔΡΙΑΣ:\n{session_history}\n\n"
        f"ΤΕΛΕΥΤΑΙΑ ΜΗΝΥΜΑΤΑ:\n{last_messages}"
    )
    new_summarised_history = response.text
    chatbot_db.update_session_history(user_id, session_id, new_summarised_history)
    return True


def assign_name_to_new_session(user_id, session_id, chat, users_message):

    if session_id is None:
        agents_decision = chat.send_message(f"Όρισε ένα συνοπτικό τίτλο για τη συνομιλία βάσει αυτού του μηνύματος κατά προτίμηση με ένα σχετικό emoji(ΧΩΡΙΣ ΝΑ ΠΕΙΣ ΑΠΟΛΥΤΩΣ ΤΙΠΟΤΑ ΑΛΛΟ):\n{users_message}")
        session_name = agents_decision.text.strip()
        session_id, session_name = chatbot_db.create_new_session(user_id, session_name)
        return session_id, session_name
    return None


def chat_with_agent(user_id, users_message, session_id=None):

    # 1. Πρόσβαση στο API
    client = set_up_agent()

    # 2. Έναρξη Chat
    chat = start_session(client)

    # 3. Ορίζω όνομα αν είναι νέα συνεδρία
    results = assign_name_to_new_session(user_id, session_id, chat, users_message)
    if results:
        session_id, session_name = results

    # 4. Φιλτράρω τις οδηγίες για τον agent
    rules = ai_guidlines.final_rules_for_specific_response(user_id, session_id, users_message)

    # 5. Αποστολή μηνύματος
    response = chat.send_message(f"ΟΔΗΓΙΕΣ:\n{rules}\n\nΜΗΝΥΜΑ ΧΡΗΣΤΗ:\n{users_message}")
    raw_response = response.text
    if not raw_response:
        raw_response = "No comment."

    # 6. Εδώ κρατάω όλη τη συνομιλία για προβολή στο frontend και τη διαχωρίζω από τη μνήμη του agent
    current_discussion = [users_message, raw_response]
    past_discussion = list(chatbot_db.fetch_discussion(user_id, session_id))
    full_discussion = past_discussion + current_discussion
    chatbot_db.save_or_update_discussion(user_id, session_id, full_discussion)

    # 7. Επιστροφή στο flask chat_now
    return chat, session_id, raw_response
