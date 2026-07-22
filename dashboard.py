import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import matplotlib.pyplot as plt

# Page setup

st.set_page_config(page_title="NovaMart Dashboard", layout="wide")


# Load data (cached so it only re-reads the CSV when the file changes)

@st.cache_data
def load_data():
    df = pd.read_csv(
        "novamart_clean.csv",
        parse_dates=["order_date", "ship_date"]
    )

    # Clean Region names
    df["region"] = (
        df["region"]
        .astype(str)
        .str.strip()      # Removes spaces
        .str.title()      # Converts east/EAST to East
    )

    return df


df = load_data()


st.title("NovaMart Dashboard — jaseem")
st.caption("Version 2 — Regional Performance & Monthly Trend")


# Sidebar filters

st.sidebar.header("Filters")

regions = sorted(df["region"].unique())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

months = sorted(df["order_month"].unique())
month_range = st.sidebar.select_slider(
    "Month range", options=months, value=(months[0], months[-1])
)

filtered = df[
    df["region"].isin(selected_regions)
    & (df["order_month"] >= month_range[0])
    & (df["order_month"] <= month_range[1])
]

if filtered.empty:
    st.warning("No orders match the current filters. Try widening your selection.")
    st.stop()


# KPI cards

col1, col2, col3 = st.columns(3)
col1.metric("Total Sales", f"${filtered['sales'].sum():,.0f}")
col2.metric("Total Profit", f"${filtered['profit'].sum():,.0f}")
col3.metric("Regions Covered", int(filtered["region"].nunique()))

st.divider()


# Chart 1 — Bar chart: Sales by Region

st.subheader("Sales by Region")
sales_by_region = filtered.groupby("region")["sales"].sum().sort_values(ascending=False)
st.bar_chart(sales_by_region)


# Chart 2 — Plotly line: Monthly Sales, one line per Region

st.subheader("Monthly Sales Trend by Region")
monthly_region = (
    filtered.groupby(["order_month", "region"])["sales"].sum().reset_index()
)
fig_line = px.line(
    monthly_region, x="order_month", y="sales", color="region", markers=True,
    labels={"order_month": "Month", "sales": "Sales ($)", "region": "Region"},
)
st.plotly_chart(fig_line, width="stretch")


# Chart 3 — Area chart: cumulative Sales over the months

st.subheader("Cumulative Sales Over Time")
monthly_total = filtered.groupby("order_month")["sales"].sum().sort_index()
cumulative_sales = monthly_total.cumsum()
st.area_chart(cumulative_sales)


# Chart 4 — matplotlib: Average Profit Margin % by Region

st.subheader("Average Profit Margin % by Region")
margin_by_region = (
    filtered.groupby("region")["profit_margin_pct"].mean().sort_values(ascending=False)
)
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(margin_by_region.index, margin_by_region.values, color="#4C72B0")
ax.set_xlabel("Average Profit Margin %")
ax.invert_yaxis()
st.pyplot(fig)


# Table — Region x Category pivot of Sales

st.subheader("Sales: Region x Category")
pivot = pd.pivot_table(
    filtered, values="sales", index="region", columns="category",
    aggfunc="sum", fill_value=0,
).round(0)
st.dataframe(pivot, width="stretch")


# NumPy analysis / alert — month-over-month growth % per region

st.subheader("Month-over-Month Region Growth")

growth_wide = monthly_region.pivot(index="order_month", columns="region", values="sales").sort_index()
growth_pct = growth_wide.pct_change() * 100

# np.where flags every cell as a Drop or Growth month
drop_flags = np.where(growth_pct < 0, "Drop", "Growth")
flag_df = pd.DataFrame(drop_flags, index=growth_pct.index, columns=growth_pct.columns)

any_drop = False
for month in growth_pct.index[1:]:
    for region in growth_pct.columns:
        value = growth_pct.loc[month, region]
        if pd.notna(value) and value < 0:
            any_drop = True
            st.warning(f"{region} sales dropped {abs(value):.1f}% in {month} vs the previous month.")

if not any_drop:
    st.success("No region posted a month-over-month sales drop in the current filter.")

with st.expander("See the full month-over-month growth % table"):
    st.dataframe(growth_pct.round(1), width="stretch")


# Download filtered data

st.divider()
csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv_bytes,
    file_name="novamart_filtered.csv",
    mime="text/csv",
)
