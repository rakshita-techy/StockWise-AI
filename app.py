
import streamlit as st
import pandas as pd

from database.db import (
    create_tables,
    add_sample_products_if_empty,
    add_more_sample_products,
    get_all_products
)

from modules.product_management import add_product
from modules.chatbot import render_chatbot


# --------------------------------
# PAGE SETTINGS
# --------------------------------

st.set_page_config(
    page_title="StockWise AI",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------
# CUSTOM BLUE DASHBOARD DESIGN
# --------------------------------

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #06142f, #081b3d);
        color: #f4f7ff;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        padding: 1rem 1.2rem 1rem 1.2rem;
        max-width: 100%;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.65rem;
    }

    h1, h2, h3, h4, p, label {
        color: #f4f7ff;
    }

    .brand {
        font-size: 25px;
        font-weight: 800;
        color: #ffffff;
        padding: 8px 2px;
        white-space: nowrap;
    }

    .brand span {
        color: #36a4ff;
    }

    .tagline {
        color: #9eb9e9;
        font-size: 12px;
        margin-bottom: 20px;
    }

    .nav-title {
        color: #7ea9e8;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        margin: 18px 0 8px 4px;
    }

    .welcome {
        font-size: 27px;
        font-weight: 800;
        margin: 6px 0 2px 0;
    }

    .welcome span {
        color: #29a4ff;
    }

    .subwelcome {
        color: #a9c0e8;
        font-size: 13px;
        margin-bottom: 15px;
    }

    .ai-heading {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 8px 2px 14px 2px;
    }

    .ai-icon {
        background: linear-gradient(135deg, #087cff, #23d4ff);
        width: 43px;
        height: 43px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
    }

    .ai-title {
        font-size: 20px;
        font-weight: 800;
        color: white;
    }

    .ai-subtitle {
        font-size: 11px;
        color: #9cb7e7;
    }

    .suggestion-label {
        color: #76a9ee;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.5px;
        padding: 10px 0 2px 0;
    }

    .chat-divider {
        border-top: 1px solid #25416c;
        margin: 12px 0;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #103c82, #10285b);
        border: 1px solid #2868c3;
        padding: 15px;
        border-radius: 15px;
        min-height: 105px;
        box-shadow: 0 5px 18px rgba(0, 75, 180, 0.14);
    }

    [data-testid="stMetricLabel"] {
        color: #c5dcff !important;
    }

    [data-testid="stMetricValue"] {
        color: white !important;
        font-weight: 800;
        font-size: clamp(16px, 1.5vw, 26px) !important;
    }

    [data-testid="stMetricDelta"] {
        color: #65e6b0 !important;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #244b83;
        border-radius: 12px;
        overflow: hidden;
    }

    div[data-testid="stChatMessage"] {
        background: #122c55;
        border: 1px solid #244b83;
        border-radius: 13px;
        padding: 10px;
        margin-bottom: 8px;
    }

    div[data-testid="stChatInput"] {
        border: 1px solid #1685ff;
        border-radius: 14px;
        background: #0a1c3a;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid #28558e;
        background: #102a52;
        color: #eaf3ff;
        font-weight: 600;
        min-height: 36px;
    }

    .stButton > button:hover {
        background: #075fe0;
        color: white;
        border-color: #39a7ff;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(13, 35, 72, 0.8);
        border: 1px solid #254b80;
        border-radius: 15px;
        padding: 12px;
    }

    [data-testid="stTabs"] button {
        color: #c5dcff;
    }

    .section-heading {
        font-size: 19px;
        font-weight: 750;
        color: white;
        margin: 8px 0;
    }

    .small-note {
        color: #91b1df;
        font-size: 12px;
    }

    hr {
        border-color: #24416d;
    }

    /* BLUE ALERT PANELS */

    [data-testid="stAlert"] {
        background-color: #102a52 !important;
        color: #ffffff !important;
        border: 1px solid #2876d8 !important;
        border-radius: 12px !important;
    }

    [data-testid="stAlert"] p {
        color: #ffffff !important;
    }

    /* BLUE EXPANDERS */

    [data-testid="stExpander"] {
        background-color: #102448 !important;
        border: 1px solid #2863a5 !important;
        border-radius: 12px !important;
    }

    [data-testid="stExpander"] summary {
        color: #ffffff !important;
    }

    [data-testid="stNotificationContent"] {
        color: #ffffff !important;
    }

    .stMarkdown, .stText {
        color: #f4f7ff;
    }

    input, textarea {
        background-color: #102448 !important;
        color: #ffffff !important;
    }

    /* SELECT BOXES */

    div[data-baseweb="select"] > div {
        background-color: #102448;
        color: white;
        border-color: #2863a5;
    }

    /* DOWNLOAD BUTTON */

    div[data-testid="stDownloadButton"] button {
        background: linear-gradient(120deg, #075fe0, #087cff);
        color: white;
        border: 1px solid #3185e8;
        border-radius: 10px;
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------
# DATABASE
# --------------------------------

create_tables()
add_sample_products_if_empty()
add_more_sample_products()

products = get_all_products()

df = pd.DataFrame([dict(p) for p in products])


# --------------------------------
# PAGE NAVIGATION STATE
# --------------------------------

if "stockwise_page" not in st.session_state:
    st.session_state.stockwise_page = "Dashboard"

selected_page = st.session_state.stockwise_page

chat_expanded = st.session_state.get("chat_expanded", False)

if chat_expanded:
    left_width, centre_width, right_width = [0.14, 0.48, 0.38]
else:
    left_width, centre_width, right_width = [0.16, 0.56, 0.28]


# --------------------------------
# THREE-PANEL LAYOUT
# --------------------------------

left_panel, centre_panel, right_panel = st.columns(
    [left_width, centre_width, right_width],
    gap="small"
)


# --------------------------------
# LEFT NAVIGATION
# --------------------------------

with left_panel:

    st.markdown(
        '<div class="brand">📦 StockWise <span>AI</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="tagline">SMART INVENTORY MANAGEMENT</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="nav-title">MAIN MENU</div>',
        unsafe_allow_html=True
    )

    navigation = [
        ("🏠", "Dashboard"),
        ("📦", "Products"),
        ("🗂️", "Categories"),
        ("🚚", "Suppliers"),
        ("🛒", "Orders"),
        ("📊", "Analytics"),
        ("🤖", "AI Agents"),
        ("📄", "Reports"),
        ("⚙️", "Settings")
    ]

    for icon, page in navigation:
        if st.button(
            f"{icon}  {page}",
            key=f"nav_{page}",
            use_container_width=True
        ):
            st.session_state.stockwise_page = page
            st.session_state.chat_expanded = False
            st.rerun()

    st.markdown("---")

    st.markdown(
        """
        <div style="
            background:linear-gradient(135deg,#073b91,#075fe0);
            padding:16px;
            border-radius:14px;
            text-align:center;
            border:1px solid #278cff;
        ">
            <div style="font-size:30px;">📈</div>
            <b style="color:white;">Smarter Inventory.<br>Greater Profit.</b>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="small-note">StockWise AI · Inventory Assistant</p>',
        unsafe_allow_html=True
    )


# --------------------------------
# CENTRE DASHBOARD
# --------------------------------

with centre_panel:

    st.markdown(
        '<div class="welcome">Welcome to <span>StockWise AI</span> 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subwelcome">Here is your inventory overview.</div>',
        unsafe_allow_html=True
    )

    total_products = len(products)

    total_stock = sum(
        p["quantity"] for p in products
    )

    total_value = sum(
        p["quantity"] * p["purchase_price"]
        for p in products
    )

    low_stock = [
        p for p in products
        if 0 < p["quantity"] < p["minimum_stock"]
    ]

    out_of_stock = [
        p for p in products
        if p["quantity"] == 0
    ]

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric("📦 Total Products", total_products)
    metric2.metric("📊 Total Stock", f"{total_stock:,}")
    metric3.metric("⚠️ Low Stock", len(low_stock))
    metric4.metric("💰 Inventory Value", f"₹{total_value:,.0f}")

    st.markdown("---")


    # --------------------------------
    # DASHBOARD PAGE
    # --------------------------------

    if selected_page == "Dashboard":

        st.markdown(
            '<div class="section-heading">📊 Inventory Overview</div>',
            unsafe_allow_html=True
        )

        chart_col, alert_col = st.columns([1.5, 1])

        with chart_col:
            with st.container(border=True):

                st.markdown("### 📈 Products by Category")

                if not df.empty:

                    category_data = (
                        df.groupby("category")
                        .size()
                        .reset_index(name="Products")
                    )

                    category_data = category_data.set_index("category")

                    st.bar_chart(category_data, height=220)

        with alert_col:
            with st.container(border=True):

                st.markdown("### 🔔 Stock Alerts")

                if low_stock:
                    for p in low_stock:
                        st.warning(
                            f"{p['product_name']} — "
                            f"{p['quantity']} units "
                            f"(Minimum: {p['minimum_stock']})"
                        )
                else:
                    st.success(
                        "All products have sufficient stock."
                    )

                if out_of_stock:
                    for p in out_of_stock:
                        st.error(
                            f"{p['product_name']} is out of stock."
                        )

        st.markdown(
            '<div class="section-heading">📦 Recent Products</div>',
            unsafe_allow_html=True
        )

        if not df.empty:

            display_columns = [
                "product_name",
                "category",
                "quantity",
                "minimum_stock",
                "supplier"
            ]

            st.dataframe(
                df[display_columns].head(10),
                use_container_width=True,
                hide_index=True
            )


    # --------------------------------
    # PRODUCTS PAGE
    # --------------------------------

    elif selected_page == "Products":

        st.markdown("### 📦 Product Management")

        search = st.text_input(
            "🔍 Search products",
            placeholder="Search by product name..."
        )

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["product_name"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        with st.expander("➕ Add a New Product"):

            with st.form("stockwise_add_product"):

                name = st.text_input("Product Name")

                category = st.selectbox(
                    "Category",
                    [
                        "Electronics",
                        "Accessories",
                        "Grocery",
                        "Stationery",
                        "Clothing",
                        "Furniture",
                        "Home & Kitchen",
                        "Other"
                    ]
                )

                col1, col2 = st.columns(2)

                with col1:

                    purchase_price = st.number_input(
                        "Purchase Price (₹)",
                        min_value=0.0
                    )

                    quantity = st.number_input(
                        "Quantity",
                        min_value=0,
                        step=1
                    )

                    supplier = st.text_input("Supplier")

                with col2:

                    selling_price = st.number_input(
                        "Selling Price (₹)",
                        min_value=0.0
                    )

                    minimum_stock = st.number_input(
                        "Minimum Stock",
                        min_value=0,
                        step=1
                    )

                submitted = st.form_submit_button("Add Product")

                if submitted:

                    if not name.strip() or not supplier.strip():

                        st.error(
                            "Enter both product name and supplier."
                        )

                    elif selling_price < purchase_price:

                        st.error(
                            "Selling price cannot be less than purchase price."
                        )

                    else:

                        add_product(
                            name.strip(),
                            category,
                            purchase_price,
                            selling_price,
                            int(quantity),
                            int(minimum_stock),
                            supplier.strip()
                        )

                        st.success("Product added successfully!")

                        st.rerun()


    # --------------------------------
    # CATEGORIES PAGE
    # --------------------------------

    elif selected_page == "Categories":

        st.markdown("### 🗂️ Product Categories")

        if not df.empty:

            category_summary = (
                df.groupby("category")
                .agg(
                    Products=("product_name", "count"),
                    Stock_Units=("quantity", "sum")
                )
                .reset_index()
            )

            st.dataframe(
                category_summary,
                use_container_width=True,
                hide_index=True
            )


    # --------------------------------
    # SUPPLIERS PAGE
    # --------------------------------

    elif selected_page == "Suppliers":

        st.markdown("### 🚚 Suppliers")

        if not df.empty:

            supplier_summary = (
                df.groupby("supplier")
                .agg(
                    Products=("product_name", "count")
                )
                .reset_index()
            )

            st.dataframe(
                supplier_summary,
                use_container_width=True,
                hide_index=True
            )


    # --------------------------------
    # ORDERS PAGE - UPDATED BLUE DESIGN
    # --------------------------------

    elif selected_page == "Orders":

        st.markdown("### 🛒 Restocking Requirements")

        st.markdown(
            """
            <div style="
                background:linear-gradient(120deg,#102f65,#164b91);
                border:1px solid #3185e8;
                border-radius:14px;
                padding:18px;
                margin:12px 0;
                color:white;
            ">
                <div style="font-size:20px;font-weight:800;">
                    📦 Inventory Restocking Centre
                </div>
                <div style="color:#c5ddff;margin-top:7px;">
                    Monitor products that need restocking and avoid
                    unexpected stock shortages.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### ⚠️ Products Requiring Restocking")

        if low_stock:

            for p in low_stock:

                st.markdown(
                    f"""
                    <div style="
                        background:linear-gradient(110deg,#102f65,#164b91);
                        border:1px solid #3185e8;
                        border-left:5px solid #ffbd4a;
                        border-radius:12px;
                        padding:18px;
                        margin:12px 0;
                        color:#ffffff;
                    ">
                        <div style="font-size:17px;font-weight:700;">
                            ⚠️ {p['product_name']}
                        </div>
                        <div style="color:#c5ddff;margin-top:8px;">
                            Available: {p['quantity']} units
                            &nbsp; | &nbsp;
                            Minimum required: {p['minimum_stock']} units
                        </div>
                        <div style="color:#70c5ff;margin-top:6px;">
                            Restocking recommended
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            st.markdown(
                """
                <div style="
                    background:#102f65;
                    border:1px solid #3185e8;
                    border-radius:12px;
                    padding:20px;
                    color:#8dffcb;
                ">
                    ✅ All products have sufficient stock.
                </div>
                """,
                unsafe_allow_html=True
            )

        if out_of_stock:

            st.markdown("#### ❌ Out-of-Stock Products")

            for p in out_of_stock:

                st.markdown(
                    f"""
                    <div style="
                        background:#102448;
                        border:1px solid #e35b72;
                        border-radius:12px;
                        padding:15px;
                        margin:10px 0;
                        color:white;
                    ">
                        ❌ <b>{p['product_name']}</b>
                        <span style="color:#ff9eae;">
                            — Currently out of stock
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.markdown(
            """
            <div style="
                background:#102448;
                border:1px solid #2863a5;
                border-radius:12px;
                padding:15px;
                margin-top:18px;
                color:#c5ddff;
            ">
                💡 <b>StockWise Tip:</b>
                Review low-stock products regularly to prevent
                interruptions in business operations.
            </div>
            """,
            unsafe_allow_html=True
        )


    # --------------------------------
    # ANALYTICS PAGE - UNCHANGED
    # --------------------------------

    elif selected_page == "Analytics":

        st.markdown("### 📊 Inventory Analytics")

        if not df.empty:

            st.markdown("#### Stock by Category")

            stock_by_category = (
                df.groupby("category")["quantity"]
                .sum()
                .reset_index()
                .set_index("category")
            )

            st.bar_chart(stock_by_category)

            st.markdown("#### Inventory Product Details")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )


    # --------------------------------
    # AI AGENTS PAGE - UPDATED BLUE DESIGN
    # --------------------------------

    elif selected_page == "AI Agents":

        st.markdown("### 🤖 StockWise AI Agents")

        st.markdown(
            """
            <div style="
                background:linear-gradient(120deg,#102f65,#164b91);
                border:1px solid #3185e8;
                border-radius:14px;
                padding:20px;
                margin:12px 0;
                color:white;
            ">
                <div style="font-size:22px;font-weight:800;">
                    ✨ Meet Your AI Inventory Assistant
                </div>
                <div style="color:#c5ddff;margin-top:8px;">
                    Intelligent assistance to monitor stock, identify risks
                    and support smarter inventory decisions.
                </div>
                <div style="
                    display:inline-block;
                    background:#075b43;
                    color:#8dffcb;
                    padding:5px 12px;
                    border-radius:20px;
                    margin-top:12px;
                    font-size:12px;
                    font-weight:700;
                ">
                    ● AI ASSISTANT AVAILABLE
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        agent_col1, agent_col2 = st.columns(2)

        with agent_col1:

            st.markdown(
                """
                <div style="
                    background:#102448;
                    border:1px solid #2863a5;
                    border-radius:12px;
                    padding:18px;
                    min-height:175px;
                ">
                    <div style="font-size:27px;">📦</div>
                    <div style="font-size:17px;font-weight:700;color:white;">
                        Inventory Monitoring Agent
                    </div>
                    <div style="color:#b8d0f5;margin-top:8px;">
                        Helps monitor product quantities and identify
                        low-stock and out-of-stock items.
                    </div>
                    <div style="color:#55d6a5;margin-top:12px;">
                        ● Ready
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with agent_col2:

            st.markdown(
                """
                <div style="
                    background:#102448;
                    border:1px solid #2863a5;
                    border-radius:12px;
                    padding:18px;
                    min-height:175px;
                ">
                    <div style="font-size:27px;">🔔</div>
                    <div style="font-size:17px;font-weight:700;color:white;">
                        Restocking Assistant
                    </div>
                    <div style="color:#b8d0f5;margin-top:8px;">
                        Identifies products below minimum stock levels
                        and helps prioritise restocking.
                    </div>
                    <div style="color:#55d6a5;margin-top:12px;">
                        ● Ready
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<br>", unsafe_allow_html=True)

        agent_col3, agent_col4 = st.columns(2)

        with agent_col3:

            st.markdown(
                """
                <div style="
                    background:#102448;
                    border:1px solid #2863a5;
                    border-radius:12px;
                    padding:18px;
                    min-height:175px;
                ">
                    <div style="font-size:27px;">📊</div>
                    <div style="font-size:17px;font-weight:700;color:white;">
                        Inventory Analytics Agent
                    </div>
                    <div style="color:#b8d0f5;margin-top:8px;">
                        Helps analyse stock quantities, product categories
                        and inventory value.
                    </div>
                    <div style="color:#55d6a5;margin-top:12px;">
                        ● Ready
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with agent_col4:

            st.markdown(
                """
                <div style="
                    background:#102448;
                    border:1px solid #2863a5;
                    border-radius:12px;
                    padding:18px;
                    min-height:175px;
                ">
                    <div style="font-size:27px;">💡</div>
                    <div style="font-size:17px;font-weight:700;color:white;">
                        Business Insights Agent
                    </div>
                    <div style="color:#b8d0f5;margin-top:8px;">
                        Provides inventory summaries and useful
                        business management suggestions.
                    </div>
                    <div style="color:#55d6a5;margin-top:12px;">
                        ● Ready
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown(
            """
            <div style="
                background:linear-gradient(120deg,#073b91,#075fe0);
                border:1px solid #3185e8;
                border-radius:12px;
                padding:17px;
                color:white;
            ">
                <div style="font-size:17px;font-weight:700;">
                    💬 Need inventory assistance?
                </div>
                <div style="color:#d6e8ff;margin-top:6px;">
                    Use the StockWise AI chatbot on the right to ask
                    questions about your actual inventory.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # --------------------------------
    # REPORTS PAGE - UNCHANGED
    # --------------------------------

    elif selected_page == "Reports":

        st.markdown("### 📄 Inventory Reports")

        if not df.empty:

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "⬇️ Download Inventory CSV",
                data=csv_data,
                file_name="stockwise_inventory.csv",
                mime="text/csv"
            )


    # --------------------------------
    # SETTINGS PAGE - UNCHANGED
    # --------------------------------

    elif selected_page == "Settings":

        st.markdown("### ⚙️ Settings")

        st.write("StockWise AI Inventory Management System")
        st.write("Database: SQLite")
        st.write("AI assistant: Google Gemini")


# --------------------------------
# RIGHT AI CHATBOT PANEL
# --------------------------------

with right_panel:

    with st.container(border=True):

        render_chatbot()


# --------------------------------
# FOOTER
# --------------------------------

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#7696c4;
        font-size:11px;
    ">
        © 2026 StockWise AI · Intelligent Inventory Management System
    </div>
    """,
    unsafe_allow_html=True
)
