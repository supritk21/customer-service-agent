"""Streamlit interface for the customer service agent."""

import re

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from src.agent import build_agent
from src.database import add_review
from src.setup_db import create_database

st.set_page_config(page_title="Store Customer Service", page_icon="🛒", layout="wide")
create_database()

SAMPLE_QUESTIONS = [
    "What products do you have?",
    "What is the price of Organic Raw Honey?",
    "What are the reviews for Organic Manuka Honey?",
    "What rating does Organic Almonds have?",
    "I'd like to order Organic Green Tea",
]

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_review" not in st.session_state:
    st.session_state.pending_review = None

with st.sidebar:
    st.title("🛒 Store assistant")
    if st.button("＋ New chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_review = None
        st.rerun()
    st.markdown("**Try asking**")
    for index, question in enumerate(SAMPLE_QUESTIONS):
        if st.button(question, key=f"sample_{index}", use_container_width=True):
            st.session_state.next_question = question

st.title("Customer service")
st.caption("Ask about products, prices, ratings, reviews, or place an order.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if st.session_state.pending_review:
    pending = st.session_state.pending_review
    with st.form("order_review", clear_on_submit=True):
        st.subheader(f"How was your {pending['product']}?")
        st.write("Your order is recorded. You can leave a review now.")
        reviewer = st.text_input("Your name (optional)")
        rating = st.slider("Rating", min_value=1, max_value=5, value=5)
        review_text = st.text_area("Your review")
        submitted = st.form_submit_button("Submit review")
        skip = st.form_submit_button("Skip for now")
    if submitted:
        if not review_text.strip():
            st.warning("Please enter a short review, or choose Skip for now.")
        else:
            add_review(pending["product_id"], float(rating), reviewer, review_text)
            st.session_state.messages.append(
                {"role": "assistant", "content": "Thanks for sharing your review!"}
            )
            st.session_state.pending_review = None
            st.rerun()
    elif skip:
        st.session_state.pending_review = None
        st.rerun()

question = st.chat_input("How can I help?")
if not question and st.session_state.get("next_question"):
    question = st.session_state.pop("next_question")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    history = [
        HumanMessage(content=m["content"]) if m["role"] == "user" else AIMessage(content=m["content"])
        for m in st.session_state.messages[:-1]
    ]
    try:
        with st.chat_message("assistant"):
            with st.spinner("Looking that up…"):
                result = build_agent().invoke({"input": question, "chat_history": history})
            answer = result["output"]
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        for action, observation in result.get("intermediate_steps", []):
            observation_text = str(observation)
            match = re.search(r"ORDER_PLACED order_id=(\d+) product_id=(\d+) product=(.*?) price=", observation_text)
            if match:
                st.session_state.pending_review = {
                    "order_id": int(match.group(1)),
                    "product_id": int(match.group(2)),
                    "product": match.group(3),
                }
                st.rerun()
    except Exception as exc:
        message = f"I couldn't reach the store assistant: {exc}"
        with st.chat_message("assistant"):
            st.error(message)
        st.session_state.messages.append({"role": "assistant", "content": message})
