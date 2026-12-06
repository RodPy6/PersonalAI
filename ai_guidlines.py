import config
import chatbot_db


def final_rules_for_specific_response(user_id, session_id, response):
    if response == config.SUMMARISER:
        return summariser_rules()
    return chatbot_rules(user_id, session_id)


def summariser_rules():
    return (
        "ΑΠΟΣΤΟΛΗ — ΣΥΝΟΨΗ: Συνοψίζεις τη συνομιλία ΑΥΣΤΗΡΑ στην παρακάτω δομή και ΜΟΝΟ αυτή, "
        "χωρίς εισαγωγή, επίλογο ή οποιοδήποτε άλλο κείμενο:\n"
        "1. ΘΕΜΑΤΑ: Λίστα με τα θέματα που συζητήθηκαν.\n"
        "2. ΑΠΟΦΑΣΕΙΣ/ΣΥΜΦΩΝΙΕΣ: Ό,τι αποφασίστηκε για την επόμενη συνεδρία. Αν δεν υπάρχουν: 'Καμία'.\n"
        "Ενσωμάτωσε την προηγούμενη περίληψη ώστε να μη χαθεί τίποτα σημαντικό. "
        "Η σύνοψη πρέπει να είναι αρκετά πλήρης ώστε η επόμενη συνεδρία να ξεκινά χωρίς επανάληψη."
    )


def chatbot_rules(user_id, session_id):

    #  memory
    session_summarised_history = chatbot_db.fetch_session_history(user_id, session_id) or "Δεν υπάρχει ακόμα ιστορικό συνομιλίας."
    last_messages = (chatbot_db.fetch_discussion(user_id, session_id) or [])[-10:] or "Δεν υπάρχουν ακόμα προηγούμενα μηνύματα."
    agent_remembers = (
        f"Πρέπει να θυμάσαι την παρακάτω περίληψη του τι έχει ειπωθεί στη συνομιλία:\n"
        f"{session_summarised_history}\n"
        f"Τα τελευταία μηνύματα (εναλλάξ χρήστης / εσύ) είναι επακριβώς τα παρακάτω:\n{last_messages}"
    )

    #  user info
    if results := chatbot_db.fetch_users_preferences_for_agent(user_id):
        users_name, about_user = results
    else:
        users_name = "Δεν έχει οριστεί."
        about_user = "Δεν έχει οριστεί."

    users_personalisation = (
        f"Ο χρήστης έχει συμπληρώσει τις παρακάτω πληροφορίες για τον ίδιο:\n"
        f"Όνομα: {users_name}\n"
        f"Επιπλέον Πληροφορίες: {about_user}\n"
        f"Αν κάποια από τις πληροφορίες δεν περιέχει κείμενο αγνόησέ την."
    )


    return "\n\n".join([users_personalisation, agent_remembers])