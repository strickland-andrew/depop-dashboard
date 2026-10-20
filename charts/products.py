
import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import (
    aggregate_sales,
    top_items,
    time_to_sell_by_category,
)


def show_products(df: pd.DataFrame) -> None:
    """Display product, brand, and inventory analysis."""

    st.header("Product and Inventory Insights")

    left, right = st.columns(2)

    # Top brands by profit
    with left:
        brands = aggregate_sales(df, "Brand")

        if not brands.empty:
            brands = brands.sort_values(
                "Profit",
                ascending=False,
            ).head(20)

            # Horizontal bars make brand names easier to read.
            brands = brands.sort_values("Profit")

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
                title="Top 20 Brands by Profit",
            )

            fig.update_layout(
                xaxis_title="Total Profit ($)",
                yaxis_title="Brand",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    # Inventory records by estimated era
    with right:
        if "Date Est." in df.columns:
            era_data = (
                df.groupby("Date Est.", dropna=False)
                .agg(
                    Items=("Profit", "count"),
                    Income=("Income", "sum"),
                    Profit=("Profit", "sum"),
                )
                .reset_index()
            )

            if not era_data.empty:
                fig = px.pie(
                    era_data,
                    names="Date Est.",
                    values="Items",
                    hole=0.45,
                    title="Items by Estimated Era",
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

    # Median days to sell by category
    time_data = time_to_sell_by_category(df)

    if not time_data.empty:
        fig = px.bar(
            time_data,
            x="Category",
            y="Median_Days",
            hover_data=[
                "Items",
                "Average_Profit",
            ],
            title="Median Days to Sell by Category",
        )

        fig.update_layout(
            xaxis_title="Category",
            yaxis_title="Median Days to Sell",
            xaxis_tickangle=-35,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # Highest-profit items
    st.subheader("Highest-Profit Items")

    items = top_items(df, limit=25)

    if items.empty:
        st.info("No item-level profit data is available.")
    else:
        st.dataframe(
            items,
            use_container_width=True,
            hide_index=True,
        )
