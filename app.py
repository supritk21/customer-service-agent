"""Streamlit interface for the customer service agent."""

import re

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from src.agent import build_agent
from src.auth import authenticate_user, register_user
from src.database import add_review
from src.setup_db import create_database

st.set_page_config(page_title="Store Customer Service", page_icon="🛒", layout="wide")
create_database()
st.markdown(
    """
    <style>
      [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #f7f8f3 0%, #f1f5ef 52%, #fbf8f1 100%);
        color: #24352a !important;
      }
      [data-testid="stAppViewContainer"] *, [data-testid="stSidebar"],
      [data-testid="stSidebar"] * { color: #24352a !important; }
      [data-testid="stHeader"] { background: transparent; }
      .block-container { max-width: 1120px; padding-top: 2rem; padding-bottom: 3rem; }
      [data-testid="stSidebar"] { background: #f5f4ee; border-right: 1px solid #e6e7de; }
      [data-testid="stChatMessage"] {
        border: 1px solid #e7e9e2; border-radius: 16px; padding: .65rem .9rem;
        background: rgba(255,255,255,.82); margin-bottom: .7rem;
      }
      [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
        border-radius: 10px; background: #fff; color: #1f2933 !important;
      }
      [data-testid="stTextInput"] input::placeholder,
      [data-testid="stTextArea"] textarea::placeholder { color: #68756a !important; opacity: 1; }
      [data-testid="stAppViewContainer"] [data-testid="stChatInput"] textarea {
        background: #202a23 !important; color: #f4f7f4 !important;
        caret-color: #f4f7f4 !important; border: none !important;
        border-radius: 4px !important; box-shadow: none !important;
      }
      [data-testid="stAppViewContainer"] [data-testid="stChatInput"],
      [data-testid="stAppViewContainer"] [data-testid="stChatInput"] > div {
        border: none !important; border-radius: 4px !important; box-shadow: none !important;
      }
      [data-testid="stAppViewContainer"] [data-testid="stChatInput"] textarea::placeholder {
        color: #c4d0c6 !important; opacity: 1 !important;
      }
      [data-testid="stAppViewContainer"] [data-testid="stChatInput"]:focus-within textarea {
        background: #202a23 !important; color: #f4f7f4 !important;
        border: none !important; box-shadow: none !important;
      }
      [data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button {
        border-radius: 10px; min-height: 2.65rem; font-weight: 600;
        background: #315e3b !important; border-color: #315e3b !important;
        color: #fff !important;
      }
      [data-testid="stAppViewContainer"] [data-testid="stButton"] button,
      [data-testid="stAppViewContainer"] [data-testid="stFormSubmitButton"] button,
      [data-testid="stAppViewContainer"] [data-testid="stButton"] button *,
      [data-testid="stAppViewContainer"] [data-testid="stFormSubmitButton"] button * {
        color: #fff !important;
      }
      [data-testid="stRadio"] [role="radiogroup"] { gap: .4rem; justify-content: center; }
      [data-testid="stRadio"] [role="radiogroup"] label {
        border-radius: 999px; padding: .35rem .7rem; background: #f2f4ed;
      }
      .auth-eyebrow {
        color: #5b755f; font-size: .75rem; font-weight: 700; letter-spacing: .13em;
        text-align: center; margin: .2rem 0 .6rem;
      }
      .auth-title { text-align: center; color: #24372a; margin: 0 0 .35rem; }
      .auth-copy { text-align: center; color: #68756a; margin: 0 0 1.35rem; }
      [data-testid="stCaptionContainer"] { color: #536456 !important; }
      @media (max-width: 700px) {
        .block-container { padding-top: 1rem; }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

SAMPLE_QUESTIONS = [
    "What products do you have?",
    "What is the price of Organic A2 Gir Cow Ghee?",
    "What are the reviews for Organic Sidr Honey?",
    "What rating does Organic Mamra Almonds have?",
    "Do you have any organic millets or lentils?",
    "What snacks are available under ₹200?",
    "What is the price and rating of Roasted Fox Nuts (Makhana)?",
    "I'd like to order 2 packs of Organic Khapli Wheat Atta",
    "Which dairy-free milk alternatives do you sell?", ]

if "auth_user" not in st.session_state:
    st.session_state.auth_user = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_review" not in st.session_state:
    st.session_state.pending_review = None
if "order_auth_prompt" not in st.session_state:
    st.session_state.order_auth_prompt = False


def start_session(user: dict) -> None:
    st.session_state.auth_user = user
    st.session_state.messages = []
    st.session_state.pending_review = None
    st.session_state.order_auth_prompt = False


if st.session_state.auth_user is None:
    left, auth_column, right = st.columns([1, 1.12, 1])
    with auth_column:
        with st.container(border=True):
            st.markdown('<div class="auth-eyebrow">GROVE &amp; GRAIN · CUSTOMER CARE</div>', unsafe_allow_html=True)
            st.markdown('<h2 class="auth-title">Welcome to the store</h2>', unsafe_allow_html=True)
            st.markdown(
                '<p class="auth-copy">Sign in to place orders and keep them with your account.</p>',
                unsafe_allow_html=True,
            )
            access_page = st.radio(
                "Account navigation",
                ["Log in", "Sign up", "Continue as guest"],
                horizontal=True,
                label_visibility="collapsed",
                key="access_navigation",
            )

            if access_page == "Continue as guest":
                start_session({"id": None, "name": "Guest", "email": None, "guest": True})
                st.rerun()

            if access_page == "Log in":
                st.subheader("Log in")
                with st.form("login_form"):
                    login_email = st.text_input("Email", key="login_email")
                    login_password = st.text_input("Password", type="password", key="login_password")
                    login_submit = st.form_submit_button("Log in", use_container_width=True)
                if login_submit:
                    user = authenticate_user(login_email, login_password)
                    if user:
                        start_session(user)
                        st.rerun()
                    st.error("Email or password is incorrect.")

            elif access_page == "Sign up":
                st.subheader("Create your account")
                with st.form("signup_form"):
                    signup_name = st.text_input("Name", key="signup_name")
                    signup_email = st.text_input("Email", key="signup_email")
                    signup_password = st.text_input("Password (10+ characters)", type="password", key="signup_password")
                    signup_confirm = st.text_input("Confirm password", type="password", key="signup_confirm")
                    signup_submit = st.form_submit_button("Create account", use_container_width=True)
                if signup_submit:
                    if signup_password != signup_confirm:
                        st.error("The passwords do not match.")
                    else:
                        ok, message = register_user(signup_name, signup_email, signup_password)
                        if ok:
                            user = authenticate_user(signup_email, signup_password)
                            start_session(user)
                            st.rerun()
                        else:
                            st.error(message)
    st.stop()

with st.sidebar:
    user = st.session_state.auth_user
    st.title("🛒 Store assistant")
    st.caption(f"Signed in as **{user['name']}**" if not user.get("guest") else "Continuing as a guest")
    if st.button("＋ New chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_review = None
        st.rerun()
    if user.get("guest"):
        st.markdown("**Have an account?**")
        if st.button("Log in", use_container_width=True):
            st.session_state.auth_user = None
            st.session_state.access_navigation = "Log in"
            st.rerun()
        if st.button("Sign up", use_container_width=True):
            st.session_state.auth_user = None
            st.session_state.access_navigation = "Sign up"
            st.rerun()
    elif st.button("Log out", use_container_width=True):
        st.session_state.auth_user = None
        st.session_state.messages = []
        st.session_state.pending_review = None
        st.session_state.access_navigation = "Log in"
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

if st.session_state.order_auth_prompt:
    st.info("Please log in or create an account before placing an order. You can continue browsing products as a guest.")
    login_col, signup_col = st.columns(2)
    with login_col:
        if st.button("Log in to place your order", use_container_width=True):
            st.session_state.auth_user = None
            st.session_state.access_navigation = "Log in"
            st.rerun()
    with signup_col:
        if st.button("Sign up to place your order", use_container_width=True):
            st.session_state.auth_user = None
            st.session_state.access_navigation = "Sign up"
            st.rerun()

if st.session_state.pending_review:
    pending = st.session_state.pending_review
    with st.form("order_review", clear_on_submit=True):
        st.subheader(f"How was your {pending['product']}?")
        st.write("Your order is recorded. You can leave a review now.")
        reviewer = st.text_input(
            "Your name",
            value="" if user.get("guest") else user["name"],
            disabled=not user.get("guest"),
        )
        rating = st.slider("Rating", min_value=1, max_value=5, value=5)
        review_text = st.text_area("Your review")
        submitted = st.form_submit_button("Submit review")
        skip = st.form_submit_button("Skip for now")
    if submitted:
        if not review_text.strip():
            st.warning("Please enter a short review, or choose Skip for now.")
        else:
            add_review(
                pending["product_id"],
                float(rating),
                reviewer or user["name"],
                review_text,
                user_id=user.get("id"),
            )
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
                result = build_agent(user_id=user.get("id")).invoke(
                    {"input": question, "chat_history": history}
                )
            answer = result["output"]
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        for _action, observation in result.get("intermediate_steps", []):
            observation_text = str(observation)
            if "LOGIN_REQUIRED" in observation_text:
                st.session_state.order_auth_prompt = True
                st.rerun()
            match = re.search(
                r"ORDER_PLACED order_id=(\d+) product_id=(\d+) product=(.*?) price=",
                observation_text,
            )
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
