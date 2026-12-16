import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE SETUP
st.set_page_config(
    page_title="BookScope",
    page_icon="📚",
    layout="wide")

# STYLE
st.markdown("""
<style>
.stApp {
    background: #0f1117;}
section[data-testid="stSidebar"] {
    background: #171a21;}

.kpi {
    background: #1b2130;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #303849;}

.kpi p {
    color: #9ca3af;
    margin: 0;}

.kpi h2 {
    color: white;
    margin: 5px 0 0;}

.insight {
    background: #1b2130;
    padding: 14px;
    border-radius: 10px;
    margin: 8px 0;
    border-left: 4px solid #4f8cff;}
</style>
""", unsafe_allow_html=True)

# DATA

books = pd.read_csv("books_clean.csv")
books = books[books["Category"] != "Default"]

# Make sure numeric columns are numeric
for col in ["Price", "Rating", "Stock_Quantity"]:
    if col in books.columns:
        books[col] = pd.to_numeric(
            books[col], errors="coerce"
        )
# SIDEBAR

st.sidebar.markdown("# 📚 BookScope")
st.sidebar.caption("Interactive Book Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Overview",
        "📊 Analytics",
        "📋 Explore Data",
        "🧠 Insights"
    ]
)

# HELPER

def kpi(icon, title, value):
    st.markdown(
        f"""
        <div class="kpi">
            <p>{icon} {title}</p>
            <h2>{value}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

# OVERVIEW

if page == "🏠 Overview":

    st.title("📚 BookScope")
    st.caption("Interactive Book Analytics Dashboard")

    st.markdown(
        """
        BookScope analyzes scraped book data to understand
        ratings, prices, categories and inventory.
        """
    )

    st.divider()

    a, b, c, d = st.columns(4)

    with a:
        kpi("📚", "Total Books", f"{len(books):,}")

    with b:
        kpi(
            "⭐",
            "Average Rating",
            f"{books['Rating'].mean():.2f}"
        )

    with c:
        kpi(
            "💷",
            "Average Price",
            f"£{books['Price'].mean():.2f}"
        )

    with d:
        kpi(
            "📂",
            "Categories",
            books["Category"].nunique()
        )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        rating = (
            books["Rating"]
            .value_counts()
            .sort_index()
            .reset_index()
        )

        rating.columns = ["Rating", "Books"]

        fig = px.bar(
            rating,
            x="Rating",
            y="Books",
            color="Rating",
            title="⭐ Rating Distribution"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        cat = (
            books["Category"]
            .value_counts()
            .head(10)
            .sort_values()
            .reset_index()
        )

        cat.columns = ["Category", "Books"]

        fig = px.bar(
            cat,
            x="Books",
            y="Category",
            orientation="h",
            title="📚 Top Categories"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
# ANALYTICS

elif page == "📊 Analytics":

    st.title("📊 Book Analytics")
    st.caption("Explore price, rating and category performance")

    # BOOKMARKS

    st.subheader("🔖 Views")

    b1, b2, b3, b4 = st.columns(4)

    if b1.button("All Books"):
        st.session_state.view = "all"

    if b2.button("⭐ Highly Rated"):
        st.session_state.view = "rating"

    if b3.button("💰 Expensive"):
        st.session_state.view = "price"

    if b4.button("Reset"):
        st.session_state.view = "all"

    if "view" not in st.session_state:
        st.session_state.view = "all"

    # FILTERS

    categories = sorted(
        books["Category"].dropna().unique()
    )

    ratings = sorted(
        books["Rating"].dropna().unique()
    )

    selected_cat = st.sidebar.multiselect(
        "Category",
        categories,
        default=categories
    )

    selected_rating = st.sidebar.multiselect(
        "Rating",
        ratings,
        default=ratings
    )

    price_range = st.sidebar.slider(
        "Price",
        float(books["Price"].min()),
        float(books["Price"].max()),
        (
            float(books["Price"].min()),
            float(books["Price"].max())
        )
    )

    # APPLY BOOKMARK

    data = books[
        books["Category"].isin(selected_cat)
        &
        books["Rating"].isin(selected_rating)
        &
        books["Price"].between(
            price_range[0],
            price_range[1]
        )
    ].copy()

    if st.session_state.view == "rating":
        data = data[data["Rating"] >= 4]

    elif st.session_state.view == "price":
        data = data[
            data["Price"] >= books["Price"].quantile(.75)
        ]

    if data.empty:
        st.warning("No books match the selected filters.")
        st.stop()

    # KPIs

    a, b, c, d = st.columns(4)

    with a:
        kpi("📚", "Books", len(data))

    with b:
        kpi(
            "⭐",
            "Avg Rating",
            f"{data['Rating'].mean():.2f}"
        )

    with c:
        kpi(
            "💷",
            "Avg Price",
            f"£{data['Price'].mean():.2f}"
        )

    with d:
        if "Stock_Quantity" in data.columns:
            stock = int(data["Stock_Quantity"].sum())
        else:
            stock = 0

        kpi("📦", "Total Stock", stock)

    st.divider()

    # CHARTS

    c1, c2 = st.columns(2)

    with c1:

        fig = px.histogram(
            data,
            x="Price",
            nbins=25,
            title="💷 Price Distribution"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with c2:

        avg_rating = (
            data.groupby("Category")["Rating"]
            .mean()
            .sort_values()
            .reset_index()
        )

        fig = px.bar(
            avg_rating,
            x="Rating",
            y="Category",
            orientation="h",
            color="Rating",
            title="⭐ Average Rating by Category"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    c3, c4 = st.columns(2)

    with c3:

        avg_price = (
            data.groupby("Category")["Price"]
            .mean()
            .sort_values()
            .reset_index()
        )

        fig = px.bar(
            avg_price,
            x="Price",
            y="Category",
            orientation="h",
            color="Price",
            title="💰 Average Price by Category"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with c4:

        fig = px.scatter(
            data,
            x="Price",
            y="Rating",
            color="Category",
            hover_name="Title",
            title="💷 Price vs ⭐ Rating"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ------------------------------------------------
    # TOP BOOKS
    # ------------------------------------------------

    st.subheader("🔥 Top 10 Most Expensive Books")

    top = (
        data.sort_values(
            "Price",
            ascending=False
        )
        .head(10)
        .copy()
    )

    top["Book"] = top["Title"].str[:40]

    fig = px.bar(
        top.sort_values("Price"),
        x="Price",
        y="Book",
        orientation="h",
        color="Rating",
        hover_name="Title"
    )

    fig.update_layout(
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==================================================
# EXPLORE DATA
# ==================================================

elif page == "📋 Explore Data":

    st.title("📋 Explore Dataset")
    st.caption("Search and explore the scraped book records")

    search = st.text_input(
        "🔎 Search by title"
    )

    categories = sorted(
        books["Category"].dropna().unique()
    )

    selected = st.multiselect(
        "Category",
        categories,
        default=categories
    )

    data = books[
        books["Category"].isin(selected)
    ].copy()

    if search:
        data = data[
            data["Title"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    st.write(
        f"Showing **{len(data):,}** books"
    )

    st.dataframe(
        data,
        use_container_width=True,
        height=550
    )

    st.download_button(
        "📥 Download CSV",
        data=data.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="BookScope_data.csv",
        mime="text/csv"
    )


# ==================================================
# INSIGHTS
# ==================================================

elif page == "🧠 Insights":

    st.title("🧠 Book Insights")
    st.caption("Key findings from the dataset")

    # ------------------------------------------------
    # SIMPLE RLS DEMO
    # ------------------------------------------------

    role = st.selectbox(
        "🔐 User Role",
        ["Admin", "Manager", "Customer"]
    )

    if role == "Admin":
        data = books.copy()

    elif role == "Manager":
        data = books[
            books["Category"].isin(
                books["Category"]
                .value_counts()
                .head(10)
                .index
            )
        ]

    else:
        data = books[
            books["Category"].isin(
                books["Category"]
                .value_counts()
                .tail(10)
                .index
            )
        ]

    # ------------------------------------------------
    # INSIGHTS
    # ------------------------------------------------

    avg_rating = (
        data.groupby("Category")["Rating"]
        .mean()
    )

    avg_price = (
        data.groupby("Category")["Price"]
        .mean()
    )

    count = data["Category"].value_counts()

    best = avg_rating.idxmax()
    worst = avg_rating.idxmin()
    expensive = avg_price.idxmax()
    cheapest = avg_price.idxmin()
    largest = count.idxmax()

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            f"""
            <div class="insight">
            ⭐ <b>Highest Rated Category</b><br>
            {best}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="insight">
            💰 <b>Most Expensive Category</b><br>
            {expensive}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="insight">
            📚 <b>Largest Category</b><br>
            {largest}
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="insight">
            ⭐ <b>Lowest Rated Category</b><br>
            {worst}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="insight">
            💷 <b>Cheapest Category</b><br>
            {cheapest}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="insight">
            📊 <b>Average Book Price</b><br>
            £{data['Price'].mean():.2f}
            </div>
            """,
            unsafe_allow_html=True
        )

    # ------------------------------------------------
    # DRILL THROUGH
    # ------------------------------------------------

    st.divider()

    st.subheader("🔍 Category Drill Through")

    category = st.selectbox(
        "Choose a category",
        sorted(data["Category"].unique())
    )

    detail = data[
        data["Category"] == category
    ].copy()

    a, b, c = st.columns(3)

    with a:
        kpi("📚", "Books", len(detail))

    with b:
        kpi(
            "⭐",
            "Rating",
            f"{detail['Rating'].mean():.2f}"
        )

    with c:
        kpi(
            "💷",
            "Price",
            f"£{detail['Price'].mean():.2f}"
        )

    st.dataframe(
        detail.sort_values(
            "Rating",
            ascending=False
        ),
        use_container_width=True
    )