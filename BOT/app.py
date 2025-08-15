import os
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from mistralai import Mistral

# --- Load API key ---
if os.path.exists(".env"):
    load_dotenv()
API_KEY = os.getenv("MISTRAL_API_KEY") or st.secrets.get("MISTRAL_API_KEY")

if not API_KEY:
    st.error("No MISTRAL_API_KEY found. Please set it in .env or Streamlit secrets.")
    st.stop()

# --- Initialize Mistral client ---
client = Mistral(api_key=API_KEY)

LOG_FILE = "chat_logs.txt"

def save_chat_log(user, bot):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        f.write(f"{timestamp} USER: {user}\n")
        f.write(f"{timestamp} BOT: {bot}\n\n")

def respond(message, chat_history):
    messages = [{
        "role": "system",
        "content": (
            "You are a calm empathetic listener. Do not be too empathetic or kind, "
            "act like a friend for the user. Keep responses short and ask one open-ended question."
        )
    }]

    for user, bot in chat_history:
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": bot})
    messages.append({"role": "user", "content": message})

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=messages,
        temperature=0.7,
        max_tokens=300
    )

    reply = response.choices[0].message.content
    chat_history.append((message, reply))
    save_chat_log(message, reply)
    return chat_history

# --- Streamlit UI ---
st.set_page_config(page_title="Empathetic Chatbot", page_icon="💬")
st.title("💬 Empathetic Chatbot (Mistral)")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- Display chat history like the 2nd script ---
for user_msg, bot_msg in st.session_state.chat_history:
    with st.chat_message("user"):
        st.markdown(user_msg)
    with st.chat_message("assistant"):
        st.markdown(bot_msg)

# --- Input box like the 2nd script ---
if prompt := st.chat_input("Type your message..."):
    st.session_state.chat_history = respond(prompt, st.session_state.chat_history)
    st.rerun()

# --- Clear conversation ---
if st.button("🗑️ Clear Conversation"):
    st.session_state.chat_history = []
    st.rerun()
