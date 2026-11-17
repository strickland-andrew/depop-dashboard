from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

from data_loader import load_data
from filters import apply_filters
from metrics import calculate_kpis

from charts.overview import show_overview
from charts.geography import show_geography
from charts.products import show_products
from charts.acquisition import show_acquisition


# -------------------------------------------------------------
# Application Configuration and Branding
# -------------------------------------------------------------

# Load the business logo used throughout the dashboard.
img = Image.open("gus_bus_vtg_logo.jpg")

# Configure the Streamlit application.
st.set_page_config(
    page_title="Depop Sales Dashboard",
    page_icon=img,
    layout="wide",
)

# Display the main application title and description.
st.title("Gus Bus Vintage")

st.caption(
    "Monitor sales performance, profitability, geography, "
    "and inventory."
)


# -------------------------------------------------------------
# Load Sales and Inventory Data
# -------------------------------------------------------------

# Define the path to the Excel workbook.
# Path(__file__).parent ensures the workbook is located
# relative to this application file.
DATA_PATH = Path(__file__).parent / "Depop.xlsx"

# Attempt to load and prepare the workbook data.
try:
    raw_df = load_data(DATA_PATH)

except Exception as error:

    # Display an error message if the workbook cannot be loaded.
    st.error(
        f"Unable to load sales data: {error}"
    )

    # Stop application execution when data loading fails.
    st.stop()


# -------------------------------------------------------------
# Sidebar: Inventory Options
# -------------------------------------------------------------

st.sidebar.subheader("Inventory Options")

# Display the business logo in the sidebar.
st.sidebar.image(image=img)

# Allow users to display sold items only.
# When enabled, unsold inventory is excluded from both views.
sold_only = st.sidebar.toggle(
    "Sold items only",
    value=False,
    help="When enabled, unsold inventory is excluded from both views.",
)

# Apply the sold-items-only option before date filtering.
# Records without a Sale Date are considered unsold.
if sold_only and "Sale Date" in raw_df.columns:
    raw_df = raw_df[
        raw_df["Sale Date"].notna()
    ].copy()


# -------------------------------------------------------------
# Apply Dashboard Date Filters
# -------------------------------------------------------------

# Separate the filtered workbook into two datasets:
# 1. sales_df: Records filtered by Sale Date.
# 2. inventory_df: Records filtered by Date Listed.
#
# date_preset identifies the selected date-range option
# and is used by the sales trend analysis.
sales_df, inventory_df, date_preset = apply_filters(raw_df)


# -------------------------------------------------------------
# Business Overview: Key Performance Indicators
# -------------------------------------------------------------

st.subheader("Business Overview")

# Calculate the primary sales performance metrics.
kpis = calculate_kpis(sales_df)

# Create six columns for the primary business KPIs.
k1, k2, k3, k4, k5, k6 = st.columns(6)

# -------------------------------------------------------------
# Primary Sales KPIs
# -------------------------------------------------------------

# Display the total number of sold items.
k1.metric(
    "Items Sold",
    f"{kpis['records']:,}",
)

# Display total recorded income.
k2.metric(
    "Total Income",
    f"${kpis['income']:,.2f}",
)

# Display average income per sold item.
# Show a dash when no valid average is available.
k3.metric(
    "Average Income",
    (
        f"${kpis['average_income']:,.2f}"
        if pd.notna(kpis["average_income"])
        else "—"
    ),
)

# Display total recorded profit.
k4.metric(
    "Total Profit",
    f"${kpis['profit']:,.2f}",
)

# Display average profit per sold item.
# Show a dash when no valid average is available.
k5.metric(
    "Average Profit",
    (
        f"${kpis['average_profit']:,.2f}"
        if pd.notna(kpis["average_profit"])
        else "—"
    ),
)

# Display profit margin as a percentage of total income.
# Show a dash when the margin cannot be calculated.
k6.metric(
    "Profit Margin",
    (
        f"{kpis['profit_margin']:.1f}%"
        if pd.notna(kpis["profit_margin"])
        else "—"
    ),
)


# -------------------------------------------------------------
# Inventory and Sales Record Counts
# -------------------------------------------------------------

# Create two columns for additional business activity metrics.
c1, c2 = st.columns(2)

# Display the number of inventory items listed
# within the selected Date Listed range.
c1.metric(
    "Inventory Listed in Period",
    f"{len(inventory_df):,}",
)

# Display the number of sold items within
# the selected Sale Date range.
c2.metric(
    "Sold Items in Period",
    f"{len(sales_df):,}",
)

# Explain the difference between the two date-based datasets.
st.caption(
    "Sales KPIs and geography use Sale Date. Inventory counts use "
    "Date Listed. An unsold item's Date Listed is its inventory-entry "
    "date; it is not a sale date."
)


# -------------------------------------------------------------
# Dashboard Navigation Tabs
# -------------------------------------------------------------

# Create the main dashboard navigation tabs.
overview_tab, geography_tab, products_tab, acquisition_tab, data_tab = (
    st.tabs(
        [
            "Overview",
            "Sales by State",
            "Product Insights",
            "Acquisition Analysis",
            "Data Explorer",
        ]
    )
)


# -------------------------------------------------------------
# Tab 1: Sales Performance Overview
# -------------------------------------------------------------

with overview_tab:

    # Display sales trends, category performance,
    # sales method comparisons, and time-to-sell analysis.
    show_overview(
        sales_df,
        date_preset,
    )


# -------------------------------------------------------------
# Tab 2: Geographic Sales Analysis
# -------------------------------------------------------------

with geography_tab:

    # Display sales performance across US states.
    show_geography(
        sales_df
    )


# -------------------------------------------------------------
# Tab 3: Product and Inventory Insights
# -------------------------------------------------------------

with products_tab:

    # Display brand performance, inventory distribution,
    # selling times, and highest-profit sold items.
    show_products(
        sales_df,
        inventory_df,
    )


# -------------------------------------------------------------
# Tab 4: Acquisition Source Analysis
# -------------------------------------------------------------

with acquisition_tab:

    # Display acquisition source profitability
    # and inventory cohort performance.
    show_acquisition(
        inventory_df
    )


# -------------------------------------------------------------
# Tab 5: Data Explorer
# -------------------------------------------------------------

with data_tab:

    st.header("Filtered Records")

    # Create separate views for sales records and inventory records.
    sales_view, inventory_view = st.tabs(
        [
            "Sales in Sale-Date Range",
            "Inventory in Listing-Date Range",
        ]
    )

    # ---------------------------------------------------------
    # Sales Records and CSV Export
    # ---------------------------------------------------------

    with sales_view:

        # Display the number of sold records matching
        # the selected Sale Date range.
        st.write(
            f"{len(sales_df):,} sold records match "
            "the selected Sale Date range."
        )

        # Display the filtered sales dataset.
        st.dataframe(
            sales_df,
            use_container_width=True,
            hide_index=True,
        )

        # Provide an option to download filtered sales records.
        st.download_button(
            "Download Sales Records CSV",
            sales_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_sales.csv",
            mime="text/csv",
        )

    # ---------------------------------------------------------
    # Inventory Records and CSV Export
    # ---------------------------------------------------------

    with inventory_view:

        # Display the number of inventory records matching
        # the selected Date Listed range.
        st.write(
            f"{len(inventory_df):,} inventory records match "
            "the selected Date Listed range."
        )

        # Display the filtered inventory dataset.
        st.dataframe(
            inventory_df,
            use_container_width=True,
            hide_index=True,
        )

        # Provide an option to download filtered inventory records.
        st.download_button(
            "Download Inventory Records CSV",
            inventory_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_inventory.csv",
            mime="text/csv",
        )


# -------------------------------------------------------------
# Metric Definitions and Data Notes
# -------------------------------------------------------------

# Provide users with explanations of the dashboard's
# calculations, reporting periods, and data-handling rules.
with st.expander("Metric Definitions and Data Notes"):

    st.markdown(
        """
        - **Income and Profit:** Sums from the workbook for sold
          items in the selected Sale Date range.

        - **Average Income/Profit:** Averages of the workbook
          values for those sold items.

        - **Profit Margin:** Total profit divided by total income.

        - **Inventory Listed in Period:** Items with Date Listed
          inside the selected range, including unsold items.

        - **Sales Trend:** Daily for Last 7/14/30 days and Month
          to date; monthly for All Dates or Custom Range.

        - **Acquisition Analysis:** Inventory cohort based on
          Date Listed; its sales figures are the recorded outcomes
          for those listed items.

        - **Time to Sell:** Uses the workbook's existing
          Time to Sell field and sold records only.

        The dashboard does not overwrite Sale Date or infer
        that an unsold item has sold.
        """
    )
