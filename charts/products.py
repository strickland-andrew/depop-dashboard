import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import aggregate_sales, time_to_sell_by_category, top_items


def show_products(sales_df: pd.DataFrame, inventory_df: pd.DataFrame) -> None:
    st.header("Product and Inventory Insights")
    left, right = st.columns(2)

    with left:
        brands = aggregate_sales(sales_df, "Brand")
        if not brands.empty:
            brands = brands.sort_values("Profit", ascending=False).head(20).sort_values("Profit")
            fig = px.bar(
                brands, x="Profit", y="Brand", orientation="h",
                hover_data=["Income", "Items", "Average_Profit"],
                title="Top 20 Brands by Profit (Sold Items)",
            )
            fig.update_layout(xaxis_title="Total Profit ($)", yaxis_title="Brand")
            st.plotly_chart(fig, use_container_width=True)

    with right:
        if "Date Est." in inventory_df.columns and not inventory_df.empty:
            era_data = (
                inventory_df.groupby("Date Est.", dropna=False)
                .agg(Items=("Date Est.", "size"))
                .reset_index()
            )
            fig = px.pie(era_data, names="Date Est.", values="Items",
                         hole=0.45, title="Inventory by Estimated Era")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No inventory records are listed within this date range.")

    time_data = time_to_sell_by_category(sales_df)
    if not time_data.empty:
        fig = px.bar(
            time_data, x="Category", y="Median_Days",
            hover_data=["Items", "Average_Profit"],
            title="Median Days to Sell by Category (Sold Items)",
        )
        fig.update_layout(xaxis_title="Category", yaxis_title="Median Days to Sell", xaxis_tickangle=-35)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Highest-Profit Sold Items")
    items = top_items(sales_df, limit=25)
    if items.empty:
        st.info("No item-level profit data is available in this sales date range.")
    else:
        st.dataframe(items, use_container_width=True, hide_index=True)

    st.subheader("Inventory Added in Selected Listing-Date Range")
    if inventory_df.empty:
        st.info("No items have a Date Listed within this date range.")
    else:
        st.caption(f"{len(inventory_df):,} inventory records match the selected Date Listed range.")
        st.dataframe(inventory_df, use_container_width=True, hide_index=True)
