import re
from datetime import datetime
from difflib import get_close_matches
import json
import os


# ---------------- CONFIG ----------------

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "bot_name": "SmartBot",
    "log_folder": "chat_logs",
    "unknown_reply": "Sorry, I don't understand.",
    "suggest_commands": ["time", "date", "menu", "stats", "export", "bye"]
}


def load_config():
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


config = load_config()


# ---------------- INTENT ENGINE ----------------

def detect_intent(text):

    text = text.lower()

    if re.search(r"\b(hi|hello|hey|hii)\b", text):
        return "greet"

    if re.search(r"\bmy name is\b", text):
        return "set_name"

    if re.search(r"\bwhat is my name\b|\bmy name\b", text):
        return "get_name"

    if re.search(r"\bwhat is your name\b|\byour name\b", text):
        return "bot_name"

    if text in ["time", "what is time", "current time"]:
        return "time"

    if text in ["date", "today date", "today's date"]:
        return "date"

    if text == "menu":
        return "menu"

    if text == "stats":
        return "stats"

    if text == "export":
        return "export"

    if text == "bye":
        return "bye"

    if text in ["thanks", "thank you"]:
        return "thanks"

    return "unknown"


# ---------------- MAIN CHATBOT ----------------

def chatbot():

    bot_name = config["bot_name"]
    log_folder = config["log_folder"]

    if not os.path.exists(log_folder):
        os.mkdir(log_folder)

    print(f"🤖 {bot_name}: Hello! I am {bot_name}.")
    print("Type 'menu' to see commands.")
    print("Type 'bye' to exit.\n")

    user_name = None
    unknown_count = 0
    total_messages = 0
    start_time = datetime.now()

    session_file = os.path.join(
        log_folder,
        f"chat_{start_time.strftime('%Y%m%d_%H%M%S')}.txt"
    )

    def save_chat(sender, msg):
        with open(session_file, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now()} | {sender}: {msg}\n")

    while True:

        user_input = input("You: ").strip()

        if not user_input:
            continue

        total_messages += 1
        save_chat("User", user_input)

        intent = detect_intent(user_input)

        # ---------- HANDLERS ----------

        if intent == "greet":
            reply = "Hi! Nice to talk with you."

        elif intent == "set_name":
            user_name = user_input.lower().split("is")[-1].strip().title()
            reply = f"Nice to meet you, {user_name}!"

        elif intent == "get_name":
            if user_name:
                reply = f"Your name is {user_name}."
            else:
                reply = "I don't know your name yet. Tell me using 'my name is ...'"

        elif intent == "bot_name":
            reply = f"My name is {bot_name}."

        elif intent == "time":
            reply = f"Current time is {datetime.now().strftime('%H:%M:%S')}"

        elif intent == "date":
            reply = f"Today's date is {datetime.now().strftime('%d-%m-%Y')}"

        elif intent == "menu":
            reply = (
                "\nCommands:\n"
                "- hi / hello\n"
                "- my name is <your name>\n"
                "- what is my name\n"
                "- what is your name\n"
                "- time\n"
                "- date\n"
                "- stats\n"
                "- export\n"
                "- bye\n"
            )

        elif intent == "stats":
            session_time = datetime.now() - start_time

            reply = (
                f"\nSession statistics\n"
                f"Total messages : {total_messages}\n"
                f"Unknown queries: {unknown_count}\n"
                f"Session time   : {str(session_time).split('.')[0]}"
            )

        elif intent == "export":
            reply = f"Your chat is already saved in:\n{session_file}"

        elif intent == "thanks":
            reply = "You're welcome 🙂"

        elif intent == "bye":

            session_time = datetime.now() - start_time

            reply = "Goodbye! Have a nice day 👋"

            save_chat(bot_name, reply)
            print(f"🤖 {bot_name}:", reply)

            print("\n📊 Final session report")
            print("Messages :", total_messages)
            print("Unknown  :", unknown_count)
            print("Session  :", str(session_time).split(".")[0])
            print("Chat log :", session_file)

            break

        else:
            # -------- fuzzy suggestion --------

            unknown_count += 1

            matches = get_close_matches(
                user_input.lower(),
                config["suggest_commands"],
                n=2,
                cutoff=0.6
            )

            if matches:
                reply = (
                    f"{config['unknown_reply']}\n"
                    f"Did you mean: {', '.join(matches)} ?"
                )
            else:
                reply = config["unknown_reply"]

        save_chat(bot_name, reply)
        print(f"🤖 {bot_name}:", reply)


chatbot()
