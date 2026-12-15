import config
import chatbot_db
import api_handling
import nikiforos_i18n
import central_intelligence
from exceptions import DatabaseError, OopsMyFaultError, APIError
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash


app = Flask(__name__)
app.secret_key = config.FLASK_SECRET_KEY
app.config["SESSION_COOKIE_DOMAIN"] = config.SESSION_COOKIE_DOMAIN
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

PUBLIC_ENDPOINTS = {"monitor_service_health"}

nikiforos_i18n.init_app(app)

@app.before_request
def protect_routes():
    if request.endpoint in PUBLIC_ENDPOINTS:
        return
    if not session.get("user_id"):
        return redirect("https://auth.nikiforos.vip/auth")


@app.context_processor
def context_processor():
    theme = central_intelligence.fetch_theme()
    return {"theme": theme}


@app.errorhandler(DatabaseError)
def database_error(e):
    app.logger.error(e)
    flash(str(e), "error")
    return redirect(url_for("chatbot"))


@app.errorhandler(OopsMyFaultError)
def oops_my_fault_error(e):
    app.logger.error(e)
    flash("Sorry, something went wrong!", "error")
    return redirect(url_for("chatbot"))


@app.errorhandler(APIError)
def api_error(e):
    app.logger.error(e)
    flash(str(e), "error")
    return redirect(url_for("chatbot"))


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.route("/chatbot/monitor_service_health")
def monitor_service_health():
    return jsonify("OK"), 200


@app.route("/")
def redirection():
    return redirect(url_for("chatbot"))


@app.route("/chatbot")
def chatbot():
    sessions = chatbot_db.fetch_past_sessions(session["user_id"])
    preferences = chatbot_db.fetch_users_preferences_for_agent(session["user_id"])
    name, about = preferences if preferences else ("", "")
    if not sessions:
        sessions = []
    return render_template("personal_ai.html", name=name, about=about, sessions=sessions, has_active_session=bool(session.get("session_id")))


@app.route("/save_preferences", methods=["POST"])
def save_settings():
    data = request.get_json()
    users_name = data["users_name"]
    about_user = data["about_user"]
    success = chatbot_db.save_preferences(session["user_id"], users_name, about_user)
    if not success:
        return "", 400
    return "", 200


@app.route("/chat", methods=["POST"])
def chat_now():
    data = request.get_json()
    users_message = data["message"]
    session_id = session.get("session_id")
    user_id = session.get("user_id")

    session_id, response = api_handling.chat_with_agent(user_id, users_message, session_id)
    session["session_id"] = session_id

    whole_conversation = chatbot_db.fetch_discussion(session["user_id"], session_id)
    if len(whole_conversation) >= 10 and len(whole_conversation) % 10 == 0:
        api_handling.summarise_session_history(user_id, session_id)

    return jsonify({"response": response})


@app.route("/new_session", methods=["GET", "POST"])
def start_new_session():
    session["full_session_name"] = None
    session["history_new"] = None
    session["session_id"] = None
    return "", 200


@app.route("/get_all_messages")
def get_full_conversation():
    session_id = session.get("session_id")
    whole_conversation = chatbot_db.fetch_discussion(session["user_id"], session_id)

    formatted_conversation = []
    for i in range(0, len(whole_conversation), 2):
        if i < len(whole_conversation):
            formatted_conversation.append({"role": "user", "content": whole_conversation[i]})
        if i + 1 < len(whole_conversation):
            formatted_conversation.append({"role": "ai", "content": whole_conversation[i + 1]})

    return jsonify({"status": "success", "messages": formatted_conversation})


@app.route("/continue_session", methods=["POST"])
def continue_session():
    data = request.form
    session_id = data["session_id"]
    session["session_id"] = session_id
    return redirect(url_for("chatbot"))


@app.route("/delete_session", methods=["POST"])
def delete_session():
    data = request.get_json()
    if not data:
        return "Το αρχείο δε μπορεί να διαγραφεί.", 400
    full_session_name = data["session_name"]
    if chatbot_db.delete_session(session["user_id"], full_session_name):
        return "Το αρχείο διαγράφηκε επιτυχώς.", 200
    return "Αποτυχία διαγραφής από τη βάση δεδομένων.", 400


@app.route("/chatbot/erase_user_data", methods=["DELETE"])
def erase_user_data():

    user_id = session.get("user_id")
    if not isinstance(user_id, int):
        return jsonify({"error": "Invalid user id."}), 400
    try:
        chatbot_db.erase_user_data(user_id)
    except DatabaseError as e:
        app.logger.exception(e)
        return jsonify({"error": "Users data were not wiped from the AI database."}), 500
    return jsonify({"success": True}), 200


if __name__ == "__main__":
    app.run(host=config.FLASK_HOST, port=5001, debug=False)
