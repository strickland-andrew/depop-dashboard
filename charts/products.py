import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import (
    aggregate_sales,
    time_to_sell_by_category,
    top_items,
)


# -------------------------------------------------------------
# Product and Inventory Insights
# -------------------------------------------------------------

def show_products(
    sales_df: pd.DataFrame,
    inventory_df: pd.DataFrame,
) -> None:
    """
    Display product-level and inventory performance insights.

    This section includes:
    - Top 20 brands ranked by total profit.
    - Inventory distribution by estimated era.
    - Median time to sell by product category.
    - Highest-profit individual sold items.
    - Inventory records added within the selected listing-date range.

    Args:
        sales_df: DataFrame containing sold inventory records.
        inventory_df: DataFrame containing inventory records.

    Returns:
        None
    """

    # ---------------------------------------------------------
    # Page Header
    # ---------------------------------------------------------

    st.header("Product and Inventory Insights")

    # ---------------------------------------------------------
    # Charts 1 and 2: Brand Performance and Inventory by Era
    # ---------------------------------------------------------

    # Create two side-by-side chart columns.
    left, right = st.columns(2)

    # ---------------------------------------------------------
    # Chart 1: Top 20 Brands by Profit
    # ---------------------------------------------------------

    with left:

        # Aggregate sales performance by brand.
        brands = aggregate_sales(
            sales_df,
            "Brand",
        )

        # Display the chart only when brand data is available.
        if not brands.empty:

            # Sort brands by total profit, select the top 20,
            # and reorder them for horizontal chart presentation.
            brands = (
                brands.sort_values(
                    "Profit",
                    ascending=False,
                )
                .head(20)
                .sort_values("Profit")
            )

            # Create a horizontal bar chart showing
            # the highest-profit brands.
            fig = px.bar(
                brands,
                x="Profit",
                y="Brand",
                orientation="h",
                hover_data=[
                    "Income",
                    "Items",
                    "Average_Profit",
                ],
                title="Top 20 Brands by Profit (Sold Items)",
            )

            # Configure chart axis labels.
            fig.update_layout(
                xaxis_title="Total Profit ($)",
                yaxis_title="Brand",
            )

            # Display the brand profit chart.
            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    # ---------------------------------------------------------
    # Chart 2: Inventory by Estimated Era
    # ---------------------------------------------------------

    with right:

        # Verify that the estimated era column exists
        # and that inventory records are available.
        if "Date Est." in inventory_df.columns and not inventory_df.empty:

            # Group inventory records by estimated era.
            # Count the number of inventory items in each group.
            era_data = (
                inventory_df.groupby(
                    "Date Est.",
                    dropna=False,
                )
                .agg(
                    Items=("Date Est.", "size"),
                )
                .reset_index()
            )

            # Create a donut chart showing the distribution
            # of inventory items across estimated eras.
            fig = px.pie(
                era_data,
                names="Date Est.",
                values="Items",
                hole=0.45,
                title="Inventory by Estimated Era",
            )

            # Display the inventory era chart.
            st.plotly_chart(
                fig,
                use_container_width=True,
            )

        else:
            # Display a message when no inventory data is available.
            st.info(
                "No inventory records are listed within this date range."
            )

    # ---------------------------------------------------------
    # Chart 3: Median Days to Sell by Category
    # ---------------------------------------------------------

    # Calculate time-to-sell statistics grouped by category.
    time_data = time_to_sell_by_category(
        sales_df
    )

    # Display the chart only when category data is available.
    if not time_data.empty:

        # Create a bar chart comparing median selling time
        # across product categories.
        fig = px.bar(
            time_data,
            x="Category",
            y="Median_Days",
            hover_data=[
                "Items",
                "Average_Profit",
            ],
            title="Median Days to Sell by Category (Sold Items)",
        )

        # Configure axis labels and rotate category names
        # to improve readability.
        fig.update_layout(
            xaxis_title="Category",
            yaxis_title="Median Days to Sell",
            xaxis_tickangle=-35,
        )

        # Display the category selling-time chart.
        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # ---------------------------------------------------------
    # Highest-Profit Sold Items
    # ---------------------------------------------------------

    st.subheader("Highest-Profit Sold Items")

    # Retrieve the 25 highest-profit individual sold items.
    items = top_items(
        sales_df,
        limit=25,
    )

    # Check whether item-level profit data is available.
    if items.empty:

        # Display an informational message when no results exist.
        st.info(
            "No item-level profit data is available "
            "in this sales date range."
        )

    else:

        # Display the highest-profit sold items in a table.
        st.dataframe(
            items,
            use_container_width=True,
            hide_index=True,
        )

    # ---------------------------------------------------------
    # Inventory Added Within Selected Listing-Date Range
    # ---------------------------------------------------------

    st.subheader(
        "Inventory Added in Selected Listing-Date Range"
    )

    # Check whether inventory records are available.
    if inventory_df.empty:

        # Display a message when no inventory records match
        # the selected listing-date range.
        st.info(
            "No items have a Date Listed within this date range."
        )

    else:

        # Display the total number of matching inventory records.
        st.caption(
            f"{len(inventory_df):,} inventory records match "
            "the selected Date Listed range."
        )

        # Display the inventory records in a detailed table.
        st.dataframe(
            inventory_df,
            use_container_width=True,
            hide_index=True,
        )
