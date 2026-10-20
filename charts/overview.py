import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import monthly_sales, aggregate_sales

def show_overview(df: pd.DataFrame) -> None:
    """ Display the main sales performance charts. """

    st.header("Sales Performance")

    left, right = st.columns(2)

    # Monthly income & profit
    with left:
        monthly = monthly_sales(df)

        if not monthly.empty:
            long_data = monthly.melt(
                id_vars="Month",
                value_vars=["Income", "Profit"],
                var_name="Metric",
                value_name="Amount",
            )

            fig = px.line(
                long_data,
                x="Month",
                y="Amount",
                color="Metric",
                markers=True,
                title="Monthly Income & Profit",
                hover_data={"Amount": ":$,.2f"}
            )

            fig.update_layout(
                xaxis_title="Month",
                yaxis_title="Amount ($)",
                legend_title="",
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
        else:
            st.info(
                "No valid sale dates are available for the monthly trend"
            )

    # Profit by category
    with right:
        categories = aggregate_sales(df, "Category")

        if not categories.empty:
            categories = categories.sort_values(
                "Profit",
                ascending=False,
            ).head(15)

            fig = px.bar(
                categories,
                x="Category",
                y="Profit",
                color="Profit",
                hover_data=["Income", "Items"],
                title="Profit by Category",
            )

            fig.update_layout(
                xaxis_title="Category",
                yaxis_title="Profit ($)",
                xaxis_tickangle=-35,
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    left, right = st.columns(2)

    # Income and profit by method
    with left:
        methods = aggregate_sales(df, "Method")

        if not methods.empty:
            long_methods = methods.melt(
                id_vars="Method",
                value_vars=["Income", "Profit"],
                var_name="Metric",
                value_name="Amount"
            )

            fig = px.bar(
                long_methods,
                x="Method",
                y="Amount",
                color="Metric",
                barmode="group",
                title="Performance by Sales Method"
            )

            fig.update_layout(
                xaxis_title="Sales Method",
                yaxis_title="Amount ($)",
                legend_title="",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    # Distribution of time to sell
    with right:
        if "Time to Sell" in df.columns:
            time_data = df.dropna(
                subset=["Time to Sell"]
            )

            if not time_data.empty:
                fig = px.histogram(
                    time_data,
                    x="Time to Sell",
                    nbins=25,
                    title="Time to Sell Distribution"
                )

                fig.update_layout(
                    xaxis_title="Days to Sell",
                    yaxis_title="Number of Items",
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

            else:
                st.info(
                    "No time-to-sell values are available"
                )