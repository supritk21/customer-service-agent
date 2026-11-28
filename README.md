# Customer Service Agent

A small Streamlit customer service chat for the sample grocery catalog. It can answer product, price, rating, and review questions, place orders in SQLite, and collect a review after an order.

## Run it

1. Install [uv](https://docs.astral.sh/uv/).
2. Copy `.env.example` to `.env` and set `GROQ_API_KEY`.
3. Run `uv sync`.
4. Run `uv run python -m src.setup_db` to create and seed `resources/store.db`.
5. Run `uv run streamlit run app.py`.

The model defaults to Groq's `openai/gpt-oss-120b`; override it with `GROQ_MODEL` if needed.
