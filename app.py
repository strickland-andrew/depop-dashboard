import pandas as pd

from pathlib import Path
from PIL import Image

import streamlit as st

from data_loader import load_data
from filters import apply_filters
from metrics import calculate_kpis

from charts.overview import show_overview
from charts.geography import show_geography
from charts.products import show_products
from charts.acquisition import show_acquisition

# --------------------------------------------------
# PAGE SETUP
# --------------------------------------------------

img = Image.open("gus_bus_vtg_logo.jpg")

st.set_page_config(
    page_title="Depop Sales Dashboard",
    page_icon=img,
    layout="wide",
)

st.title("Gus Bus Vintage")
st.caption(
    "Monitor sales performance, profitability, "
    "geography, and inventory."
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

DATA_PATH = Path(__file__).parent / "Depop.xlsx"

try:
    df = load_data(DATA_PATH)
except Exception as error:
    st.error(f"Unable to load sales data: {error}")
    st.stop()

# --------------------------------------------------
# SOLD TOGGLE BUTTON
# --------------------------------------------------

st.sidebar.subheader("Inventory Options")

st.sidebar.image(image=img)

sold_only = st.sidebar.toggle(
    "Sold items only",
    value=False,
    help="When enabled, show only items with a recorded Sale Date."
)

if sold_only:
    if "Sale Date" not in df.columns:
        st.error("The dataset does not contain a Sold Date column.")
        st.stop()

    df = df[df["Sale Date"].notna()].copy()

# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

df = apply_filters(df)


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("Business Overview")

kpis = calculate_kpis(df)

k1, k2, k3, k4, k5, k6 = st.columns(6)

k1.metric(
    "Records",
    f"{kpis['records']:,}",
)

k2.metric(
    "Total Income",
    f"${kpis['income']:,.2f}",
)

k3.metric(
    "Average Income",
    (
        f"${kpis['average_income']:,.2f}"
        if pd.notna(kpis["average_income"])
        else "—"
    ),
)

k4.metric(
    "Total Profit",
    f"${kpis['profit']:,.2f}",
)

average_profit = kpis["average_profit"]

k5.metric(
    "Average Profit",
    (
        f"${average_profit:,.2f}"
        if kpis["records"] > 0
        and average_profit == average_profit
        else "—"
    ),
)

margin = kpis["profit_margin"]

k6.metric(
    "Profit Margin",
    f"{margin:.1f}%"
    if margin == margin
    else "—",
)

st.caption(
    f"Acquisition cost: "
    f"${kpis['acquisition_cost']:,.2f}"
    if kpis["acquisition_cost"] == kpis["acquisition_cost"]
    else "Acquisition cost unavailable"
)

st.caption(
    f"Records with a sale date: "
    f"{kpis['sales_with_dates']:,}"
)


# --------------------------------------------------
# DASHBOARD NAVIGATION
# --------------------------------------------------

overview_tab, geography_tab, products_tab, acquisition_tab, data_tab = st.tabs(
    [
        "Overview",
        "Sales by State",
        "Product Insights",
        "Acquisition Analysis",
        "Data Explorer",
    ]
)


# Overview charts
with overview_tab:
    show_overview(df)


# Geographic report
with geography_tab:
    show_geography(df)


# Product and inventory analysis
with products_tab:
    show_products(df)

# Acquisition analysis
with acquisition_tab:
    show_acquisition(df)

# Raw data and CSV export
with data_tab:
    st.header("Filtered Sales Records")

    st.write(
        f"{len(df):,} records match the selected filters."
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Records as CSV",
        data=csv_data,
        file_name="filtered_sales.csv",
        mime="text/csv",
    )


# --------------------------------------------------
# METRIC DEFINITIONS
# --------------------------------------------------

with st.expander("Metric Definitions and Data Notes"):
    st.markdown(
        """
        - **Income:** Sum of the workbook's Income column.
        - **Profit:** Sum of the workbook's Profit column.
        - **Average income:** Average of the Income column.
        - **Average profit:** Average of the Profit column.
        - **Profit margin:** Total profit divided by total income.
        - **Acquisition cost:** Sum of the Acq. Cost column.
        - **State map:** Includes recognized two-letter US
          state abbreviations only.
        - **Time to sell:** Uses the existing Time to Sell column.

        Financial values are taken directly from the workbook.
        This dashboard does not recalculate item-level profit.

        The sidebar date filter uses Sale Date when available,
        otherwise Date Listed. Records with missing dates remain
        included in the filtered data.
        """
    )
