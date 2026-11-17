import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import aggregate_sales, sales_trend


def show_overview(sales_df: pd.DataFrame, date_preset: str) -> None:
    st.header("Sales Performance")
    daily = date_preset in {"Last 7 days", "Last 14 days", "Last 30 days", "Month to date"}
    trend = sales_trend(sales_df, daily=daily)
    left, right = st.columns(2)

    with left:
        if not trend.empty:
            long_data = trend.melt(
                id_vars="Period", value_vars=["Income", "Profit"],
                var_name="Metric", value_name="Amount",
            )
            cadence = "Daily" if daily else "Monthly"
            fig = px.line(
                long_data, x="Period", y="Amount", color="Metric",
                markers=True, title=f"{cadence} Income & Profit",
                hover_data={"Amount": ":$,.2f"},
            )
            fig.update_layout(
                xaxis_title="Sale Date" if daily else "Sale Month",
                yaxis_title="Amount ($)", legend_title="",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No sold items with Sale Dates fall within this date range.")

    with right:
        categories = aggregate_sales(sales_df, "Category")
        if not categories.empty:
            categories = categories.sort_values("Profit", ascending=False).head(15)
            fig = px.bar(
                categories, x="Category", y="Profit", color="Profit",
                hover_data=["Income", "Items"], title="Profit by Category",
            )
            fig.update_layout(
                xaxis_title="Category", yaxis_title="Profit ($)",
                xaxis_tickangle=-35, coloraxis_showscale=False,
            )
            st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        methods = aggregate_sales(sales_df, "Method")
        if not methods.empty:
            long_methods = methods.melt(
                id_vars="Method", value_vars=["Income", "Profit"],
                var_name="Metric", value_name="Amount",
            )
            fig = px.bar(
                long_methods, x="Method", y="Amount", color="Metric",
                barmode="group", title="Performance by Sales Method",
            )
            fig.update_layout(xaxis_title="Sales Method", yaxis_title="Amount ($)", legend_title="")
            st.plotly_chart(fig, use_container_width=True)

    with right:
        if "Time to Sell" in sales_df.columns:
            time_data = sales_df.dropna(subset=["Time to Sell"])
            if not time_data.empty:
                fig = px.histogram(time_data, x="Time to Sell", nbins=25, title="Time to Sell Distribution")
                fig.update_layout(xaxis_title="Days to Sell", yaxis_title="Number of Sold Items")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No time-to-sell values are available in this sales date range.")
