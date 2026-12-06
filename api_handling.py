import config
import requests
import chatbot_db
import ai_guidlines
from exceptions import APIError, OopsMyFaultError


def chat_with_niki404os(message: str):
    try:
        response = requests.post("http://localhost:11434/api/chat",
                                    json={
                                        "model": config.AI_MODEL,
                                        "messages": [{"role": "user",
                                                      "content": message}],
                                        "stream": False,
                                        "think": False
                                        },
                                    timeout=120
                                    )

        status_code = response.status_code
        if status_code == 400:
            raise OopsMyFaultError("Bad request: missing parameters or invalid JSON.")
        if status_code == 404:
            raise OopsMyFaultError("Not found, e.g. a model name that doesn't exist.")
        if status_code == 429:
            raise OopsMyFaultError("Too many requests.")
        if status_code == 500:
            raise APIError("Internal error, e.g. the model failed to generate.")
        if status_code != 200:
            raise APIError("Ollama API call failed.")
        return response.json()["message"]["content"]

    except (OopsMyFaultError, APIError):
        raise
    except Exception as e:
        raise APIError("Ollama API call failed.") from e


def summarise_session_history(user_id, session_id):
    whole_conversation = chatbot_db.fetch_discussion(user_id, session_id)
    last_messages = whole_conversation[-10:]
    session_history = chatbot_db.fetch_session_history(user_id, session_id)
    summariser_rules = ai_guidlines.final_rules_for_specific_response(user_id, session_id, config.SUMMARISER)

    message = (f"ΟΔΗΓΙΕΣ:\n{summariser_rules}\n\n"
               f"ΤΡΕΧΟΝ ΙΣΤΟΡΙΚΟ ΣΥΝΕΔΡΙΑΣ:\n{session_history}\n\n"
               f"ΤΕΛΕΥΤΑΙΑ ΜΗΝΥΜΑΤΑ:\n{last_messages}"
               )
    new_summarised_history = chat_with_niki404os(message)

    chatbot_db.update_session_history(user_id, session_id, new_summarised_history)
    return True


def assign_name_to_new_session(user_id, session_id, users_message):

    if session_id is None:
        agents_decision = chat_with_niki404os(f"Όρισε ένα συνοπτικό τίτλο για τη συνομιλία βάσει αυτού του μηνύματος κατά προτίμηση με ένα σχετικό emoji(ΧΩΡΙΣ ΝΑ ΠΕΙΣ ΑΠΟΛΥΤΩΣ ΤΙΠΟΤΑ ΑΛΛΟ):\n{users_message}")
        session_name = agents_decision.strip()
        session_id, session_name = chatbot_db.create_new_session(user_id, session_name)
        return session_id, session_name
    return None


def chat_with_agent(user_id, users_message, session_id=None):

    # 1. Ορίζω όνομα αν είναι νέα συνεδρία
    results = assign_name_to_new_session(user_id, session_id, users_message)
    if results:
        session_id, session_name = results

    # 2. Φιλτράρω τις οδηγίες για τον agent
    rules = ai_guidlines.final_rules_for_specific_response(user_id, session_id, users_message)

    # 3. Αποστολή μηνύματος
    response = chat_with_niki404os(f"ΟΔΗΓΙΕΣ:\n{rules}\n\nΜΗΝΥΜΑ ΧΡΗΣΤΗ:\n{users_message}")

    if not response:
        response = "No comment."

    # 4. Εδώ κρατάω όλη τη συνομιλία για προβολή στο frontend και τη διαχωρίζω από τη μνήμη του agent
    current_discussion = [users_message, response]
    past_discussion = list(chatbot_db.fetch_discussion(user_id, session_id))
    full_discussion = past_discussion + current_discussion
    chatbot_db.save_or_update_discussion(user_id, session_id, full_discussion)

    # 5. Επιστροφή στο flask chat_now
    return session_id, response
