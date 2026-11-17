from pathlib import Path
import pandas as pd
from PIL import Image
import streamlit as st

from data_loader import load_data
from filters import apply_filters
from metrics import calculate_kpis
from charts.overview import show_overview
from charts.geography import show_geography
from charts.products import show_products
from charts.acquisition import show_acquisition

img = Image.open("gus_bus_vtg_logo.jpg")
st.set_page_config(page_title="Depop Sales Dashboard", page_icon=img, layout="wide")
st.title("Gus Bus Vintage")
st.caption("Monitor sales performance, profitability, geography, and inventory.")

DATA_PATH = Path(__file__).parent / "Depop.xlsx"
try:
    raw_df = load_data(DATA_PATH)
except Exception as error:
    st.error(f"Unable to load sales data: {error}")
    st.stop()

st.sidebar.subheader("Inventory Options")
st.sidebar.image(image=img)
sold_only = st.sidebar.toggle(
    "Sold items only", value=False,
    help="When enabled, unsold inventory is excluded from both views.",
)
if sold_only and "Sale Date" in raw_df.columns:
    raw_df = raw_df[raw_df["Sale Date"].notna()].copy()

sales_df, inventory_df, date_preset = apply_filters(raw_df)

st.subheader("Business Overview")
kpis = calculate_kpis(sales_df)
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Items Sold", f"{kpis['records']:,}")
k2.metric("Total Income", f"${kpis['income']:,.2f}")
k3.metric("Average Income", f"${kpis['average_income']:,.2f}" if pd.notna(kpis["average_income"]) else "—")
k4.metric("Total Profit", f"${kpis['profit']:,.2f}")
k5.metric("Average Profit", f"${kpis['average_profit']:,.2f}" if pd.notna(kpis["average_profit"]) else "—")
k6.metric("Profit Margin", f"{kpis['profit_margin']:.1f}%" if pd.notna(kpis["profit_margin"]) else "—")

c1, c2 = st.columns(2)
c1.metric("Inventory Listed in Period", f"{len(inventory_df):,}")
c2.metric("Sold Items in Period", f"{len(sales_df):,}")
st.caption(
    "Sales KPIs and geography use Sale Date. Inventory counts use Date Listed. "
    "An unsold item's Date Listed is its inventory-entry date; it is not a sale date."
)

overview_tab, geography_tab, products_tab, acquisition_tab, data_tab = st.tabs(
    ["Overview", "Sales by State", "Product Insights", "Acquisition Analysis", "Data Explorer"]
)
with overview_tab:
    show_overview(sales_df, date_preset)
with geography_tab:
    show_geography(sales_df)
with products_tab:
    show_products(sales_df, inventory_df)
with acquisition_tab:
    show_acquisition(inventory_df)
with data_tab:
    st.header("Filtered Records")
    sales_view, inventory_view = st.tabs(["Sales in Sale-Date Range", "Inventory in Listing-Date Range"])
    with sales_view:
        st.write(f"{len(sales_df):,} sold records match the selected Sale Date range.")
        st.dataframe(sales_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download Sales Records CSV",
            sales_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_sales.csv", mime="text/csv",
        )
    with inventory_view:
        st.write(f"{len(inventory_df):,} inventory records match the selected Date Listed range.")
        st.dataframe(inventory_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download Inventory Records CSV",
            inventory_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_inventory.csv", mime="text/csv",
        )

with st.expander("Metric Definitions and Data Notes"):
    st.markdown(
        """
        - **Income and Profit:** Sums from the workbook for sold items in the selected Sale Date range.
        - **Average income/profit:** Averages of the workbook values for those sold items.
        - **Profit margin:** Total profit divided by total income.
        - **Inventory listed in period:** Items with Date Listed inside the selected range, including unsold items.
        - **Sales trend:** Daily for Last 7/14/30 days and Month to date; monthly for All Dates or Custom Range.
        - **Acquisition analysis:** Inventory cohort based on Date Listed; its sales figures are the recorded outcomes for those listed items.
        - **Time to sell:** Uses the workbook's existing Time to Sell field and sold records only.

        The dashboard does not overwrite Sale Date or infer that an unsold item has sold.
        """
    )
