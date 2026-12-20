import subprocess
import sys
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Book Scraping Dashboard",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Web Scraping & Book Analysis Dashboard")
st.write("Explore scraped book data using interactive filters and charts.")

# Scrape fresh data button
if st.button("🚀 Scrape Fresh Data", type="primary"):

    with st.spinner("Scraping website... Please wait."):

        try:
            result = subprocess.run(
                [sys.executable, "scraper.py"],
                capture_output=True,
                text=True,
                check=True
            )

            st.success("Scraping completed successfully!")

            if result.stdout:
                st.text(result.stdout)

            st.rerun()

        except subprocess.CalledProcessError as e:
            st.error("Scraping failed!")
            st.code(e.stderr)



# Load dataset
try:
    df = pd.read_csv("books_dataset.csv")
except FileNotFoundError:
    st.error("books_dataset.csv not found. Run scraper.py first.")
    st.stop()

# Data cleaning
df = df.drop_duplicates(subset="Title").copy()

df["Price"] = (
    df["Price"].astype(str)
    .str.replace("£", "", regex=False)
    .str.replace("Â", "", regex=False)
    .str.strip()
)

df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")

df = df.dropna(subset=["Price", "Rating"])

# Sidebar filters
st.sidebar.header("🔍 Filters")

min_price = float(df["Price"].min())
max_price = float(df["Price"].max())

price_range = st.sidebar.slider(
    "Select Price Range (£)",
    min_value=min_price,
    max_value=max_price,
    value=(min_price, max_price)
)

rating_options = sorted(df["Rating"].unique())

selected_ratings = st.sidebar.multiselect(
    "Select Ratings",
    options=rating_options,
    default=rating_options
)

search_text = st.sidebar.text_input("Search Book Title")

# Filter data
filtered_df = df[
    (df["Price"] >= price_range[0]) &
    (df["Price"] <= price_range[1]) &
    (df["Rating"].isin(selected_ratings))
]

if search_text:
    filtered_df = filtered_df[
        filtered_df["Title"].str.contains(
            search_text, case=False, na=False
        )
    ]

# Metrics
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Books", len(filtered_df))

if len(filtered_df) > 0:
    c2.metric("Average Price (£)", f"{filtered_df['Price'].mean():.2f}")
    c3.metric("Average Rating", f"{filtered_df['Rating'].mean():.2f} / 5")
    c4.metric("Highest Price (£)", f"{filtered_df['Price'].max():.2f}")
else:
    c2.metric("Average Price (£)", "0")
    c3.metric("Average Rating", "0")
    c4.metric("Highest Price (£)", "0")

st.divider()

# Charts
if len(filtered_df) > 0:

    left, right = st.columns(2)

    with left:
        st.subheader("Books by Rating")

        rating_counts = filtered_df["Rating"].value_counts().sort_index()

        fig1 = px.bar(
            x=rating_counts.index,
            y=rating_counts.values,
            labels={"x": "Rating", "y": "Number of Books"},
            title="Rating Distribution"
        )

        st.plotly_chart(fig1, use_container_width=True)

    with right:
        st.subheader("Price Distribution")

        fig2 = px.histogram(
            filtered_df,
            x="Price",
            nbins=20,
            title="Book Prices"
        )

        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Price vs Rating")

    fig3 = px.scatter(
        filtered_df,
        x="Rating",
        y="Price",
        hover_name="Title",
        title="Book Price and Rating Relationship"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # Data table
    st.subheader("📋 Scraped Books Dataset")

    st.dataframe(filtered_df, use_container_width=True)

    # CSV download
    csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "⬇️ Download CSV Dataset",
        data=csv_data,
        file_name="filtered_books_dataset.csv",
        mime="text/csv"
    )

    # Excel download
    excel_data = None

    with pd.ExcelWriter(
        "filtered_books.xlsx", engine="openpyxl"
    ) as writer:
        filtered_df.to_excel(writer, index=False)

    with open("filtered_books.xlsx", "rb") as f:
        excel_data = f.read()

    st.download_button(
        "⬇️ Download Excel Dataset",
        data=excel_data,
        file_name="filtered_books.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.warning("No books found for the selected filters.")

st.caption("Built with Python, Pandas, Streamlit and Plotly.")
st.title(...)
