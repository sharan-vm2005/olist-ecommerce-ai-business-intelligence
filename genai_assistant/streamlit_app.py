
import streamlit as st

from app.assistant_service import answer_business_question
from app.queries import (
    get_top_product_categories,
    get_revenue_by_state,
    get_business_summary
)

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Olist AI Business Intelligence",
    page_icon="📊",
    layout="wide"
)

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #F3F6FA;
    color: #24364B;
}

/* Page spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Main headings */
h1, h2, h3 {
    color: #142D4E !important;
}

/* Normal text */
.stMarkdown p,
.stMarkdown li,
.stMarkdown strong,
.stMarkdown em {
    color: #24364B !important;
}

/* Sidebar text visibility */
[data-testid="stSidebar"] {
    background-color: #142D4E !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] strong,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] .stMarkdown {
    color: #FFFFFF !important;
}

/* Sidebar secondary text */
[data-testid="stSidebar"] small {
    color: #C5D4E8 !important;
}
/* KPI cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE4EF;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 5px rgba(20, 45, 78, 0.04);
}

div[data-testid="stMetric"] label {
    color: #52657D !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #142D4E !important;
}

/* Input field */
.stTextInput input {
    background-color: #FFFFFF !important;
    color: #24364B !important;
    border: 1px solid #C7D2E2 !important;
    border-radius: 8px !important;
}

.stTextInput input::placeholder {
    color: #7B8798 !important;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #FFFFFF !important;
    color: #142D4E !important;
    border: 1px solid #C7D2E2 !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #E5EDF8 !important;
    border-color: #4472C4 !important;
    color: #142D4E !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4EF !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

/* Chat text */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] em,
[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3 {
    color: #24364B !important;
}

/* Markdown inside the main page */
[data-testid="stMain"] .stMarkdown p,
[data-testid="stMain"] .stMarkdown li,
[data-testid="stMain"] .stMarkdown strong {
    color: #24364B !important;
}

/* Data tables */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("📊 Olist BI")

    st.markdown("### AI Business Intelligence")

    st.caption("E-Commerce Analytics Platform")

    st.divider()

    st.markdown("### Supported Topics")

    st.markdown("""
    🛍️ Product Category Revenue

    🌎 Customer State Revenue

    📈 Business Summary

    👥 Customer & Order Metrics
    """)

    st.divider()

    st.markdown("### Technology Stack")

    st.markdown("""
    - PostgreSQL
    - Python
    - SQL
    - Gemini AI
    - Streamlit
    - Power BI
    """)

    st.divider()

    st.caption("Portfolio Project | E-Commerce Analytics")


# ==================================================
# HEADER
# ==================================================

st.title("Olist AI Business Insights Assistant")

st.markdown(
    "Explore e-commerce performance using real PostgreSQL data "
    "and AI-generated business insights."
)

st.divider()


# ==================================================
# BUSINESS OVERVIEW KPIs
# ==================================================

st.subheader("Business Overview")

try:

    orders, revenue, items, customers = get_business_summary()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        label="Total Orders",
        value=f"{orders:,}"
    )

    col2.metric(
        label="Product Revenue",
        value=f"R$ {revenue:,.0f}"
    )

    col3.metric(
        label="Order Items",
        value=f"{items:,}"
    )

    col4.metric(
        label="Unique Customers",
        value=f"{customers:,}"
    )

except Exception as e:

    st.warning(f"Unable to load business metrics: {e}")


st.divider()


# ==================================================
# FALLBACK WHEN GEMINI IS UNAVAILABLE
# ==================================================

def generate_fallback_answer(question):

    question_lower = question.lower()

    # Product category questions
    if any(word in question_lower for word in [
        "category", "categories", "product", "products"
    ]):

        results = get_top_product_categories()

        answer = """
### Top Product Categories by Revenue

The following figures are retrieved directly from PostgreSQL.

| Rank | Category | Product Revenue |
|---|---|---|
"""

        for rank, (category, revenue) in enumerate(results, start=1):

            answer += (
                f"| {rank} | {category} | "
                f"R$ {revenue:,.2f} |\n"
            )

        return answer

    # State or regional revenue questions
    elif any(word in question_lower for word in [
        "state", "states", "region", "regional"
    ]):

        results = get_revenue_by_state()

        answer = """
### Revenue by Customer State

The following figures are retrieved directly from PostgreSQL.

| Rank | State | Product Revenue |
|---|---|---|
"""

        for rank, (state, revenue) in enumerate(results, start=1):

            answer += (
                f"| {rank} | {state} | "
                f"R$ {revenue:,.2f} |\n"
            )

        return answer

    # Business summary questions
    else:

        orders, revenue, items, customers = get_business_summary()

        return f"""
### Business Summary

| Metric | Value |
|---|---:|
| Total Orders | {orders:,} |
| Product Revenue | R$ {revenue:,.2f} |
| Total Order Items | {items:,} |
| Unique Customers | {customers:,} |

*These figures are retrieved directly from PostgreSQL.*
"""


# ==================================================
# QUESTION PROCESSING
# ==================================================

def process_question(question):

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    try:

        with st.spinner(
            "Analyzing database results and generating business insights..."
        ):

            answer = answer_business_question(question)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:

        # Gemini temporary overload
        if "503" in str(e):

            answer = generate_fallback_answer(question)

            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "⚠️ Gemini is temporarily unavailable. "
                    "Here are the results retrieved directly from PostgreSQL.\n\n"
                    + answer
                )
            })

        else:

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"An error occurred: {e}"
            })


# ==================================================
# SUGGESTED QUESTIONS
# ==================================================

st.subheader("Ask Your Business Question")

st.caption(
    "Choose a suggested question or enter your own business question."
)

col1, col2, col3 = st.columns(3)

with col1:

    if st.button(
        "🛍️ Top Product Categories",
        use_container_width=True
    ):

        process_question(
            "Which product categories generate the most revenue?"
        )

with col2:

    if st.button(
        "🌎 Revenue by State",
        use_container_width=True
    ):

        process_question(
            "Which customer state generates the most revenue?"
        )

with col3:

    if st.button(
        "📈 Business Summary",
        use_container_width=True
    ):

        process_question(
            "Give me an overall business summary."
        )


# ==================================================
# CUSTOM QUESTION INPUT
# ==================================================

with st.form("business_question_form"):

    question = st.text_input(
        "Your Business Question",
        placeholder="Example: Which product categories generate the most revenue?"
    )

    submitted = st.form_submit_button(
        "Generate Business Insight",
        use_container_width=True
    )

if submitted:

    if question.strip():

        process_question(question.strip())

    else:

        st.warning("Please enter a business question.")


# ==================================================
# CHAT HISTORY
# ==================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


st.divider()

st.subheader("Business Insights")

if not st.session_state.messages:

    st.info(
        "Your business insights will appear here. "
        "Try one of the suggested questions above."
    )

else:

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


# ==================================================
# CLEAR CONVERSATION
# ==================================================

if st.session_state.messages:

    st.divider()

    if st.button("🗑️ Clear Conversation"):

        st.session_state.messages = []

        st.rerun()
