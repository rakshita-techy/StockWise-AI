
import streamlit as st
import time
from database.db import get_all_products
from google import genai


# ==================================================
# STOCKWISE AI CONFIGURATION
# ==================================================

MODEL_NAME = "gemini-3.6-flash"

SUGGESTED_QUESTIONS = [
    "How many products are available in my inventory?",
    "What is the total stock quantity?",
    "What is the total value of my inventory?",
    "Give me a complete inventory summary.",
    "Which products need restocking?",
    "Which products are out of stock?",
    "Show me the lowest-stock products.",
    "Which product has the highest stock?",
    "Which products have sufficient stock?",
    "Show me the details of the Laptop.",
    "How many categories are available?",
    "Which category has the most products?",
    "Show me products in a category.",
    "Which products have the highest profit margin?",
    "Which products should I reorder first?",
    "How can I avoid stock shortages?",
    "Give me business improvement suggestions.",
    "How can I reduce inventory costs?",
    "Which products should I monitor?",
    "Explain inventory management."
]


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def safe_number(value):
    """Convert database values into numbers safely."""
    try:
        return float(value or 0)
    except (ValueError, TypeError):
        return 0.0


def prepare_inventory(products):

    inventory_details = []

    total_products = len(products)
    total_stock = 0
    total_inventory_value = 0
    low_stock_products = []
    out_of_stock_products = []
    category_counts = {}

    for p in products:

        name = str(p["product_name"] or "Unknown")
        category = str(p["category"] or "Uncategorized")
        quantity = safe_number(p["quantity"])
        minimum_stock = safe_number(p["minimum_stock"])
        purchase_price = safe_number(p["purchase_price"])
        selling_price = safe_number(p["selling_price"])
        supplier = str(p["supplier"] or "Not available")

        total_stock += quantity
        total_inventory_value += quantity * purchase_price

        category_counts[category] = (
            category_counts.get(category, 0) + 1
        )

        if quantity == 0:
            out_of_stock_products.append(name)

        elif quantity < minimum_stock:
            low_stock_products.append(name)

        inventory_details.append(
            f"""
Product: {name}
Category: {category}
Quantity: {quantity:g}
Minimum Stock: {minimum_stock:g}
Purchase Price: ₹{purchase_price:,.2f}
Selling Price: ₹{selling_price:,.2f}
Supplier: {supplier}
"""
        )

    inventory_context = (
        "\n".join(inventory_details)
        if inventory_details
        else "No products are currently available."
    )

    category_summary = "\n".join(
        f"{category}: {count} products"
        for category, count in category_counts.items()
    )

    inventory_summary = f"""
TOTAL PRODUCTS: {total_products}
TOTAL STOCK UNITS: {total_stock:g}
TOTAL INVENTORY PURCHASE VALUE: ₹{total_inventory_value:,.2f}

LOW-STOCK PRODUCTS: {len(low_stock_products)}
LOW-STOCK PRODUCT NAMES: {", ".join(low_stock_products) or "None"}

OUT-OF-STOCK PRODUCTS: {len(out_of_stock_products)}
OUT-OF-STOCK PRODUCT NAMES: {", ".join(out_of_stock_products) or "None"}

CATEGORY SUMMARY:
{category_summary or "No categories available."}
"""

    return inventory_context, inventory_summary


# ==================================================
# LOCAL INVENTORY ANSWERS - NO GEMINI API REQUIRED
# ==================================================

def get_local_inventory_answer(question, products):

    q = question.lower().strip()

    total_products = len(products)

    total_stock = sum(
        safe_number(p["quantity"]) for p in products
    )

    total_value = sum(
        safe_number(p["quantity"]) *
        safe_number(p["purchase_price"])
        for p in products
    )

    low_stock = [
        p for p in products
        if 0 < safe_number(p["quantity"])
        < safe_number(p["minimum_stock"])
    ]

    out_of_stock = [
        p for p in products
        if safe_number(p["quantity"]) == 0
    ]

    if any(x in q for x in [
        "how many products",
        "total products",
        "number of products"
    ]):
        return (
            f"You currently have **{total_products} products** "
            "in your inventory."
        )

    if any(x in q for x in [
        "total stock",
        "stock quantity",
        "total quantity",
        "stock units"
    ]):
        return (
            f"Your total available stock is "
            f"**{total_stock:g} units**."
        )

    if any(x in q for x in [
        "inventory value",
        "total value",
        "stock value",
        "purchase value"
    ]):
        return (
            f"Your total inventory purchase value is "
            f"**₹{total_value:,.2f}**."
        )

    if "low stock" in q or "need restocking" in q:
        if not low_stock:
            return "There are currently no low-stock products."

        names = "\n".join(
            f"- {p['product_name']}: {p['quantity']} units"
            for p in low_stock
        )

        return f"**Products requiring restocking:**\n\n{names}"

    if "out of stock" in q:
        if not out_of_stock:
            return "There are currently no out-of-stock products."

        names = "\n".join(
            f"- {p['product_name']}"
            for p in out_of_stock
        )

        return f"**Out-of-stock products:**\n\n{names}"

    if "inventory summary" in q or "complete inventory" in q:
        return (
            "### Inventory Summary\n\n"
            f"- Total products: **{total_products}**\n"
            f"- Total stock: **{total_stock:g} units**\n"
            f"- Inventory purchase value: **₹{total_value:,.2f}**\n"
            f"- Low-stock products: **{len(low_stock)}**\n"
            f"- Out-of-stock products: **{len(out_of_stock)}**"
        )

    return None


# ==================================================
# GEMINI AI RESPONSE
# ==================================================

def ask_gemini(question, products, history=None):

    client = None

    try:

        # Read API key
        api_key = st.secrets.get("GEMINI_API_KEY", "")

        if not api_key:
            return (
                "Gemini API key is missing.\n\n"
                "Please check .streamlit/secrets.toml."
            )

        client = genai.Client(api_key=api_key)

        # Prepare inventory information
        inventory_context, inventory_summary = (
            prepare_inventory(products)
        )

        # Prepare conversation history
        conversation_context = ""

        if history:

            for message in history[-12:]:

                role = (
                    "User"
                    if message["role"] == "user"
                    else "StockWise AI"
                )

                conversation_context += (
                    f"{role}: {message['content']}\n"
                )

        # AI instructions
        prompt = f"""
You are StockWise AI, an intelligent inventory management assistant.

YOUR IDENTITY:
You are a friendly, helpful and intelligent AI assistant
for inventory management and general questions.

PERSONALITY:
- Communicate naturally like ChatGPT.
- Understand normal human language.
- Answer questions without requiring predefined question patterns.
- Respond naturally to greetings and casual conversations.
- If asked your name, say StockWise AI.
- Be friendly, professional and helpful.
- Give clear and accurate answers.
- Explain difficult topics in simple language.
- Use headings and bullet points when useful.
- Understand follow-up questions using previous conversation.
- Avoid unnecessarily repeating the user's question.

YOUR CAPABILITIES:

1. Answer general knowledge questions.
2. Explain artificial intelligence and technology.
3. Explain business and management concepts.
4. Analyse actual inventory information.
5. Identify low-stock products.
6. Identify out-of-stock products.
7. Calculate inventory value and stock quantities.
8. Compare product categories.
9. Calculate profit margins when data is available.
10. Suggest restocking requirements.
11. Recommend ways to reduce inventory costs.
12. Give business improvement suggestions.
13. Explain how StockWise AI works.

INVENTORY RULES:

- Use the actual database information supplied below.
- Use the inventory summary for total counts and values.
- Never invent product names, quantities or prices.
- Calculate answers using the supplied information.
- If information is unavailable, say so honestly.
- Do not claim to modify the database.
- Do not claim an order has been placed.
- Inventory value means quantity multiplied by purchase price.
- Do not confuse inventory value with sales revenue or profit.

IMPORTANT:
- You are an INVENTORY MANAGEMENT assistant.
- You are NOT a stock-market or investment assistant.
- You can answer general questions too.
- Do not restrict yourself to the suggested questions.

ACTUAL INVENTORY SUMMARY:
{inventory_summary}

ACTUAL PRODUCT DATABASE:
{inventory_context}

PREVIOUS CONVERSATION:
{conversation_context}

CURRENT USER QUESTION:
{question}

INSTRUCTIONS FOR YOUR RESPONSE:
Answer the current question directly.
Use actual inventory data whenever the question is about inventory.
For general questions, provide a useful general answer.
Keep the answer easy to understand.
"""

        # Gemini request with retries
        response = None

        for attempt in range(4):

            try:

                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt
                )

                break

            except Exception as e:

                error = str(e).lower()

                temporary_error = (
                    "503" in error
                    or "unavailable" in error
                    or "high demand" in error
                    or "overloaded" in error
                    or "429" in error
                )

                if temporary_error and attempt < 3:

                    # Do not repeatedly retry quota errors.
                    if "429" in error:
                        raise

                    wait_time = 2 ** (attempt + 1)
                    time.sleep(wait_time)

                else:
                    raise

        # Get Gemini answer
        answer = response.text if response else None

        if answer and answer.strip():
            return answer.strip()

        return (
            "Sorry! I couldn't generate a response. "
            "Please try asking again."
        )

    except Exception as e:

        error_details = str(e)
        error_lower = error_details.lower()

        if (
            "503" in error_details
            or "unavailable" in error_lower
            or "high demand" in error_lower
            or "overloaded" in error_lower
        ):

            return (
                "⚠️ **Gemini server is temporarily busy.**\n\n"
                "Google's AI service is experiencing high demand. "
                "Please wait a little and try again."
            )

        if "429" in error_details:

            return (
                "⚠️ **Gemini request limit reached.**\n\n"
                "Your free API request limit may have been reached. "
                "Please wait for the quota to reset before trying again."
            )

        return (
            "⚠️ **Gemini AI connection problem**\n\n"
            f"Error: `{type(e).__name__}`\n\n"
            f"Details: {error_details[:400]}\n\n"
            "Please check your API key, model availability "
            "and internet connection."
        )

    finally:

        if client is not None:

            try:
                client.close()
            except Exception:
                pass


# ==================================================
# MAIN CHATBOT RESPONSE
# ==================================================

def get_chatbot_response(user_question):

    try:

        products = get_all_products()

        # First, try answering from the database.
        # These questions do not consume Gemini API requests.
        local_answer = get_local_inventory_answer(
            user_question, products
        )

        if local_answer:
            return local_answer

        # Use Gemini for other questions.
        history = st.session_state.get(
            "stockwise_messages", []
        )

        # Exclude current user question from history.
        if history and history[-1]["role"] == "user":
            history = history[:-1]

        return ask_gemini(
            question=user_question,
            products=products,
            history=history[-6:]
        )

    except Exception as e:

        return (
            "Something went wrong while processing your question.\n\n"
            f"Error: `{type(e).__name__}: {str(e)[:400]}`"
        )


# ==================================================
# NEW CONVERSATION
# ==================================================

def start_new_conversation():

    if st.session_state.stockwise_messages:

        st.session_state.stockwise_history.insert(
            0,
            st.session_state.stockwise_messages.copy()
        )

    st.session_state.stockwise_messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 Welcome to **StockWise AI**!\n\n"
                "I'm your intelligent inventory assistant. "
                "Ask me anything about inventory, business, "
                "technology or general topics. "
                "How can I help you?"
            )
        }
    ]


# ==================================================
# CHATBOT INTERFACE
# ==================================================

def render_chatbot():

    # Initialize chat messages
    if "stockwise_messages" not in st.session_state:

        st.session_state.stockwise_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 👋 Welcome to **StockWise AI**!\n\n"
                    "I'm your intelligent inventory assistant. "
                    "You can ask me questions in your own words. "
                    "How can I help you today?"
                )
            }
        ]

    # Initialize conversation history
    if "stockwise_history" not in st.session_state:
        st.session_state.stockwise_history = []

    if "stockwise_pending_question" not in st.session_state:
        st.session_state.stockwise_pending_question = None

    # ==================================================
    # CHATBOT HEADING
    # ==================================================

    st.markdown(
        """
        <div class="ai-heading">
            <div class="ai-icon">🤖</div>
            <div>
                <div class="ai-title">AI Assistant</div>
                <div class="ai-subtitle">
                    Your intelligent inventory assistant
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ==================================================
    # NEW CONVERSATION AND EXPAND BUTTONS
    # ==================================================

    new_col, expand_col = st.columns([3, 1])

    with new_col:

        if st.button(
            "＋ New conversation",
            key="new_stockwise_chat",
            use_container_width=True
        ):

            start_new_conversation()
            st.rerun()

    with expand_col:

        if st.button(
            "⛶ Expand",
            key="expand_stockwise_chat",
            use_container_width=True
        ):

            st.session_state.chat_expanded = not (
                st.session_state.get("chat_expanded", False)
            )

            st.rerun()

    chat_tab, history_tab = st.tabs(
        ["💬 Chat", "◷ History"]
    )

    # ==================================================
    # CHAT TAB
    # ==================================================

    with chat_tab:

        st.markdown(
            '<div class="suggestion-label">'
            'SUGGESTED QUESTIONS</div>',
            unsafe_allow_html=True
        )

        # Suggested questions
        for i, suggestion in enumerate(SUGGESTED_QUESTIONS):

            if st.button(
                "✦  " + suggestion,
                key=f"stockwise_suggestion_{i}",
                use_container_width=True
            ):

                st.session_state.stockwise_pending_question = (
                    suggestion
                )

                st.rerun()

        st.markdown(
            '<div class="chat-divider"></div>',
            unsafe_allow_html=True
        )

        # Display previous messages
        for message in st.session_state.stockwise_messages:

            with st.chat_message(
                message["role"],
                avatar=(
                    "🤖"
                    if message["role"] == "assistant"
                    else "👤"
                )
            ):

                st.markdown(message["content"])

        # User input
        typed_question = st.chat_input(
            "Ask StockWise AI anything...",
            key="stockwise_chat_input"
        )

        # Handle typed or suggested question
        question = (
            st.session_state.stockwise_pending_question
            or typed_question
        )

        if question:

            st.session_state.stockwise_pending_question = None

            # Add user message
            st.session_state.stockwise_messages.append(
                {
                    "role": "user",
                    "content": question
                }
            )

            # Generate AI response
            with st.chat_message(
                "assistant",
                avatar="🤖"
            ):

                with st.spinner(
                    "StockWise AI is thinking... 💙"
                ):

                    answer = get_chatbot_response(question)

                st.markdown(answer)

            # Save AI response
            st.session_state.stockwise_messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

    # ==================================================
    # HISTORY TAB
    # ==================================================

    with history_tab:

        st.markdown("### Previous conversations")

        if not st.session_state.stockwise_history:

            st.info(
                "Your previous conversations will appear here."
            )

        else:

            for i, conversation in enumerate(
                st.session_state.stockwise_history
            ):

                first_question = next(
                    (
                        message["content"]
                        for message in conversation
                        if message["role"] == "user"
                    ),
                    "Conversation"
                )

                with st.expander(first_question[:45]):

                    for message in conversation:

                        speaker = (
                            "You"
                            if message["role"] == "user"
                            else "StockWise AI"
                        )

                        st.markdown(
                            f"**{speaker}:** {message['content']}"
                        )

                    if st.button(
                        "Open this conversation",
                        key=f"open_history_{i}"
                    ):

                        st.session_state.stockwise_messages = (
                            conversation.copy()
                        )

                        st.rerun()
