# Customer Service Agent

A Streamlit customer service chat for the sample grocery catalog. Customers can create an account, log in, or continue as a guest. It answers product, price, rating, and review questions, places orders in SQLite, and collects a review after an order. Registered customers' orders and reviews are associated with their user account; guest activity remains anonymous.

Passwords are stored as salted PBKDF2 hashes. This is a learning prototype; production authentication should also include email verification, password reset, rate limiting, and HTTPS.

## Run it

1. Install [uv](https://docs.astral.sh/uv/).
2. Copy `.env.example` to `.env` and set `GROQ_API_KEY`.
3. Run `uv sync`.
4. Run `uv run python -m src.setup_db` to create and seed `resources/store.db`.
5. Run `uv run streamlit run app.py`.

The model defaults to Groq's `openai/gpt-oss-120b`; override it with `GROQ_MODEL` if needed.
