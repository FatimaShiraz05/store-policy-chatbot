"""Streamlit demo of the store policy chatbot.
    streamlit run app.py
"""
import streamlit as st

import bot

REPO = "https://github.com/FatimaShiraz05/store-policy-chatbot"
EXAMPLES = ["How long does delivery take to Sabah?", "Boleh saya pulangkan barang?", "Mere paise wapas kab milenge?", "Do you sell car tyres?"]

st.set_page_config(page_title="Store Policy Chatbot", page_icon="💬", layout="centered")
sections = st.cache_resource(bot.load)()

with st.sidebar:
    st.header("The shop's policies")
    st.caption("The bot may only use this text. The shop is fictional.")
    for s in sections:
        with st.expander(s.title):
            st.write(s.text)
            st.caption(s.urdu)

st.title("💬 Store Policy Chatbot")
st.write("Answers customer questions **only from the shop's own policies** and shows the source. "
         "If the policies do not cover a question, it says so and gives the contact address.")
st.caption("Ask in English, Malay or Roman Urdu. Roman Urdu questions are answered in Roman Urdu and English, the others in English. This online demo runs without an AI model.")

def ask(question: str) -> None:
    st.session_state.chat = st.session_state.chat[-18:] + [("user", question, None), ("assistant", None, bot.answer(question, sections))]


if "chat" not in st.session_state:
    st.session_state.chat = []
    for q in st.query_params.get_all("q")[:3]:  # a link can open with questions: ?q=...&q=...
        if q.strip():
            ask(q.strip()[:300])


cols = st.columns(2)
for i, q in enumerate(EXAMPLES):
    cols[i % 2].button(q, on_click=ask, args=(q,), width="stretch")

typed = st.chat_input("Ask about delivery, returns, payment...", max_chars=300)
if typed and typed.strip():
    ask(typed.strip())

for role, text, result in st.session_state.chat:
    with st.chat_message(role):
        if role == "user":
            st.text(text)
        else:
            st.markdown(result["answer"])
            if "english" in result:
                st.markdown("**English:** " + result["english"])
            st.caption("📄 Source: " + ", ".join(result["sources"]) if result["sources"] else "No matching policy, so no answer was made up.")

st.divider()
st.caption(f"Built by Fatima Shiraz · Python, Streamlit · [Code and test results on GitHub]({REPO})")
