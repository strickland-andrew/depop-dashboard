import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import aggregate_sales, sales_trend


# -------------------------------------------------------------
# Sales Performance Overview
# -------------------------------------------------------------

def show_overview(sales_df: pd.DataFrame, date_preset: str) -> None:
    """
    Display an overview of sales performance.

    This section includes:
    - Daily or monthly income and profit trends.
    - Profit comparisons by product category.
    - Income and profit performance by sales method.
    - Distribution of time taken to sell items.

    Args:
        sales_df: DataFrame containing sold inventory records.
        date_preset: Currently selected sales date-range preset.

    Returns:
        None
    """

    # ---------------------------------------------------------
    # Page Header
    # ---------------------------------------------------------

    st.header("Sales Performance")

    # Determine whether the selected date range should display
    # daily or monthly sales trends.
    daily = date_preset in {
        "Last 7 days",
        "Last 14 days",
        "Last 30 days",
        "Month to date",
    }

    # Generate the sales trend data using the selected time interval.
    trend = sales_trend(
        sales_df,
        daily=daily,
    )

    # ---------------------------------------------------------
    # Charts 1 and 2: Sales Trends and Category Performance
    # ---------------------------------------------------------

    # Create two side-by-side chart columns.
    left, right = st.columns(2)

    # ---------------------------------------------------------
    # Chart 1: Income and Profit Trends
    # ---------------------------------------------------------

    with left:

        # Check whether sales trend data is available.
        if not trend.empty:

            # Convert the trend DataFrame into long format.
            # This allows Income and Profit to share one line chart.
            long_data = trend.melt(
                id_vars="Period",
                value_vars=["Income", "Profit"],
                var_name="Metric",
                value_name="Amount",
            )

            # Set the chart description based on the selected
            # daily or monthly reporting interval.
            cadence = "Daily" if daily else "Monthly"

            # Create a line chart comparing income and profit.
            fig = px.line(
                long_data,
                x="Period",
                y="Amount",
                color="Metric",
                markers=True,
                title=f"{cadence} Income & Profit",
                hover_data={
                    "Amount": ":$,.2f",
                },
            )

            # Configure chart axis labels and legend formatting.
            fig.update_layout(
                xaxis_title="Sale Date" if daily else "Sale Month",
                yaxis_title="Amount ($)",
                legend_title="",
            )

            # Display the sales trend chart.
            st.plotly_chart(
                fig,
                use_container_width=True,
            )

        else:
            # Display a message when no sales trend data is available.
            st.info(
                "No sold items with Sale Dates fall within this date range."
            )

    # ---------------------------------------------------------
    # Chart 2: Profit by Product Category
    # ---------------------------------------------------------

    with right:

        # Aggregate sales performance by product category.
        categories = aggregate_sales(
            sales_df,
            "Category",
        )

        # Display the chart only when category data is available.
        if not categories.empty:

            # Sort categories by profit and display the top 15.
            categories = (
                categories.sort_values(
                    "Profit",
                    ascending=False,
                )
                .head(15)
            )

            # Create a bar chart showing profit by category.
            fig = px.bar(
                categories,
                x="Category",
                y="Profit",
                color="Profit",
                hover_data=["Income", "Items"],
                title="Profit by Category",
            )

            # Format chart axes and category labels.
            fig.update_layout(
                xaxis_title="Category",
                yaxis_title="Profit ($)",
                xaxis_tickangle=-35,
                coloraxis_showscale=False,
            )

            # Display the category profit chart.
            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    # ---------------------------------------------------------
    # Charts 3 and 4: Sales Methods and Time to Sell
    # ---------------------------------------------------------

    # Create another set of side-by-side chart columns.
    left, right = st.columns(2)

    # ---------------------------------------------------------
    # Chart 3: Performance by Sales Method
    # ---------------------------------------------------------

    with left:

        # Aggregate sales performance by sales method.
        methods = aggregate_sales(
            sales_df,
            "Method",
        )

        # Display the chart only when sales method data exists.
        if not methods.empty:

            # Convert Income and Profit into long format
            # for grouped bar chart visualization.
            long_methods = methods.melt(
                id_vars="Method",
                value_vars=["Income", "Profit"],
                var_name="Metric",
                value_name="Amount",
            )

            # Create a grouped bar chart comparing sales methods.
            fig = px.bar(
                long_methods,
                x="Method",
                y="Amount",
                color="Metric",
                barmode="group",
                title="Performance by Sales Method",
            )

            # Configure axis labels and legend formatting.
            fig.update_layout(
                xaxis_title="Sales Method",
                yaxis_title="Amount ($)",
                legend_title="",
            )

            # Display the sales method comparison chart.
            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    # ---------------------------------------------------------
    # Chart 4: Time to Sell Distribution
    # ---------------------------------------------------------

    with right:

        # Check whether the Time to Sell column exists.
        if "Time to Sell" in sales_df.columns:

            # Remove records with missing time-to-sell values.
            time_data = sales_df.dropna(
                subset=["Time to Sell"]
            )

            # Display the histogram when valid data is available.
            if not time_data.empty:

                # Create a histogram showing how long items
                # take to sell after being listed.
                fig = px.histogram(
                    time_data,
                    x="Time to Sell",
                    nbins=25,
                    title="Time to Sell Distribution",
                )

                # Configure histogram axis labels.
                fig.update_layout(
                    xaxis_title="Days to Sell",
                    yaxis_title="Number of Sold Items",
                )

                # Display the time-to-sell distribution.
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

            else:
                # Display a message when no time-to-sell data exists.
                st.info(
                    "No time-to-sell values are available "
                    "in this sales date range."
                )
