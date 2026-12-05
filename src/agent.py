"""LangChain customer service agent and its store tools."""

import os

from dotenv import load_dotenv

load_dotenv()

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_groq import ChatGroq

from src.database import find_product, list_products, list_reviews, place_order
from src.reviews_api import get_product_rating


@tool
def search_products(query: str = "") -> str:
    """Find products by name, category, or product description. Use for catalog and product contents questions."""
    products = list_products(query)
    if not products:
        return "No matching products found."
    return "\n".join(
        f"{p['name']} (ID {p['id']}) — ₹{p['price']:.2f}; category: {p['category']}; "
        f"organic: {'yes' if p['is_organic'] else 'no'}; {p['description']}"
        for p in products
    )


@tool
def get_product_details(product_name: str) -> str:
    """Get a product's exact description, price, rating, and review count by its name."""
    product = find_product(product_name)
    if not product:
        return f"No product found matching {product_name!r}."
    rating = get_product_rating(product["id"])
    return (
        f"{product['name']} (ID {product['id']}): ₹{product['price']:.2f}. "
        f"{product['description']} Category: {product['category']}. "
        f"Average rating: {rating['average_rating']:.2f}/5 from {rating['review_count']} reviews."
    )


@tool
def get_product_reviews(product_name: str) -> str:
    """Show up to five randomly selected customer reviews for a product."""
    product = find_product(product_name)
    if not product:
        return f"No product found matching {product_name!r}."
    reviews = list_reviews(product["id"], 5)
    if not reviews:
        return "This product has no reviews yet."
    return "\n".join(
        f"{review['rating']}/5 — {review['review_text']} (by {review['reviewer_name']})"
        for review in reviews
    )


def build_agent(user_id: int | None = None) -> AgentExecutor:
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        temperature=0,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a friendly customer service assistant for a small grocery store."
                "Use the store tools for product facts, prices, ratings, reviews, and orders; "
                "never guess store data. Answer clearly and briefly. Show prices in Indian Rupees (₹)(the prices in database are in indian rupees). "
                "Orders are one item per request. Place an order only after a clear request to buy. "
                "A guest cannot place an order; if the order tool says LOGIN_REQUIRED, explain that the customer must log in or sign up first. "
                "After an order succeeds, confirm the item and price and tell the customer they can "
                "leave a rating and short review below. Do not claim an order succeeded unless the tool confirms it."

                "Do not answer any other question other than it related to the store, product or order or reviews."
                "If question is not related to the store say ask related to product or order. "
            ),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]
    )
    @tool
    def place_product_order(product_name: str) -> str:
        """Place one order for a product by name. Call only when the customer explicitly asks to order or buy it."""
        if user_id is None:
            return "LOGIN_REQUIRED: The customer must log in or create an account before placing an order."
        order = place_order(product_name, user_id=user_id)
        if not order:
            return f"ORDER_FAILED: No product found matching {product_name!r}."
        return (
            f"ORDER_PLACED order_id={order['order_id']} product_id={order['id']} "
            f"product={order['name']} price=₹{order['price']:.2f}"
        )

    tools = [search_products, get_product_details, get_product_reviews, place_product_order]
    return AgentExecutor(
        agent=create_tool_calling_agent(llm, tools, prompt),
        tools=tools,
        verbose=False,
        return_intermediate_steps=True,
        max_iterations=5,
    )
