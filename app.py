import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# --------------------------
# Load ENV & OpenAI Client
# --------------------------
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --------------------------
# Files for Memory & Notes
# --------------------------
MEMORY_FILE = "korvia_memory.json"
NOTES_FILE = "korvia_notes.json"


def load_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


memory_data = load_json(MEMORY_FILE)
notes_data = load_json(NOTES_FILE)

# --------------------------
# Page Setup
# --------------------------
st.set_page_config(page_title="Korvia OS", page_icon="⚡", layout="wide")

st.markdown("""
    <h1 style='text-align:center;color:#48cae4;font-family:Poppins;'>
        ⚡ Korvia OS
    </h1>
    <p style='text-align:center;color:#a3b3c5'>
        Elegant • Calm • Intelligent
    </p>
    <hr>
""", unsafe_allow_html=True)

# --------------------------
# Sidebar Controls
# --------------------------
st.sidebar.title("⚙️ Korvia OS Controls")
mode = st.sidebar.radio("Select Mode", ["Chat", "Summarizer", "Notes"])

st.sidebar.markdown("---")
st.sidebar.markdown(
    "<small style='color:#48cae4;'>Built by Krish • 2025</small>",
    unsafe_allow_html=True
)

# --------------------------
# Mode: Chat
# --------------------------
if mode == "Chat":
    st.subheader("💬 Chat with Korvia")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = memory_data.get("history", [])

    user_input = st.text_input("Type your message:")

    if st.button("Send"):
        if user_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_input})

            try:
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system",
                         "content": "You are Korvia OS, an intelligent, calm and elegant AI assistant created by Krish."},
                        *st.session_state.chat_history
                    ]
                )
                reply = response.choices[0].message.content

                st.session_state.chat_history.append({"role": "assistant", "content": reply})

                memory_data["history"] = st.session_state.chat_history
                save_json(MEMORY_FILE, memory_data)

            except Exception as e:
                st.error(f"Error: {e}")

    if st.button("Clear Chat Memory"):
        st.session_state.chat_history = []
        if os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
        st.success("Chat memory cleared.")

    # Display Chat
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"🧑 **You:** {msg['content']}")
        else:
            st.markdown(f"🤖 **Korvia:** {msg['content']}")

# --------------------------
# Mode: Summarizer
# --------------------------
elif mode == "Summarizer":
    st.subheader("🧠 Text Summarizer")

    text = st.text_area("Paste text to summarize:", height=240)

    if st.button("Summarize"):
        if text.strip():
            try:
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You summarize text clearly in 5 lines."},
                        {"role": "user", "content": text}
                    ]
                )
                summary = response.choices[0].message.content
                st.success("Summary created:")
                st.info(summary)
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter text.")

# --------------------------
# Mode: Notes
# --------------------------
elif mode == "Notes":
    st.subheader("🗂️ Save Notes")

    title = st.text_input("Note Title")
    content = st.text_area("Write note here:", height=200)

    if st.button("Save Note"):
        if title and content:
            notes_data[title] = content
            save_json(NOTES_FILE, notes_data)
            st.success("Note saved.")
        else:
            st.warning("Enter both title and content.")

    if st.button("Show All Notes"):
        if notes_data:
            for t, c in notes_data.items():
                st.markdown(f"### 📘 {t}")
                st.write(c)
                st.markdown("---")
        else:
            st.info("No notes saved yet.")

# --------------------------
# Footer
# --------------------------
st.markdown(
    "<hr><center><span style='color:#48cae4;'>⚡ Korvia OS • Build in Public</span></center>",
    unsafe_allow_html=True
)
