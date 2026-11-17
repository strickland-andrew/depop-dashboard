import streamlit as st
import plotly.express as px

from metrics import acquisition_summary


def show_acquisition(inventory_df):
    """
    Display acquisition source analysis for the inventory.

    This section provides:
    - Total profit by acquisition source.
    - Average profit per item by acquisition source.
    - A detailed performance table for each acquisition source.

    Inventory counts are based on Date Listed. Income and profit
    represent the recorded results for those listed items, making
    this a listing-cohort analysis.
    """

    # ---------------------------------------------------------
    # Page Header and Description
    # ---------------------------------------------------------

    st.header("Acquisition Source Analysis")

    st.caption(
        "Inventory counts are based on Date Listed. Income and profit "
        "shown here are the recorded results for those listed items; "
        "this is a listing-cohort view."
    )

    # ---------------------------------------------------------
    # Generate Acquisition Summary
    # ---------------------------------------------------------

    # Calculate inventory and financial metrics grouped by
    # acquisition source.
    summary = acquisition_summary(inventory_df)

    # Display an informational message if no acquisition data
    # is available for the selected listing-date range.
    if summary.empty:
        st.info(
            "No acquisition source data is available for the "
            "selected listing-date range."
        )
        return

    # ---------------------------------------------------------
    # Chart 1: Total Profit by Acquisition Source
    # ---------------------------------------------------------

    st.subheader("Profit by Acquisition Source")

    # Sort acquisition sources by total profit in ascending order
    # to make the horizontal bar chart easier to read.
    profit_chart = px.bar(
        summary.sort_values("Profit", ascending=True),
        x="Profit",
        y="Acq. From",
        orientation="h",
        title="Total Profit by Acquisition Source",
        labels={
            "Profit": "Total Profit ($)",
            "Acq. From": "Acquisition Source",
        },
        text_auto=".2f",
    )

    # Display the chart using the full available container width.
    st.plotly_chart(
        profit_chart,
        use_container_width=True,
    )

    # ---------------------------------------------------------
    # Chart 2: Average Profit per Item
    # ---------------------------------------------------------

    st.subheader("Average Profit per Item")

    # Sort acquisition sources by average profit in ascending order.
    average_chart = px.bar(
        summary.sort_values("Average_Profit", ascending=True),
        x="Average_Profit",
        y="Acq. From",
        orientation="h",
        title="Average Profit by Acquisition Source",
        labels={
            "Average_Profit": "Average Profit ($)",
            "Acq. From": "Acquisition Source",
        },
        text_auto=".2f",
    )

    # Display the average profit chart.
    st.plotly_chart(
        average_chart,
        use_container_width=True,
    )

    # ---------------------------------------------------------
    # Acquisition Source Performance Table
    # ---------------------------------------------------------

    st.subheader("Acquisition Source Performance")

    # Define the columns displayed in the performance table.
    display_columns = [
        "Acq. From",
        "Items",
        "Items_Sold",
        "Sell_Through_Rate",
        "Acquisition_Cost",
        "Income",
        "Profit",
        "Average_Income",
        "Average_Profit",
        "Average_Days_To_Sell",
        "Return_on_Cost",
    ]

    # Apply appropriate number and currency formatting.
    # Percentages are displayed to one decimal place,
    # while financial values are displayed as currency.
    formatted_summary = summary[display_columns].style.format(
        {
            "Sell_Through_Rate": "{:.1f}%",
            "Acquisition_Cost": "${:,.2f}",
            "Income": "${:,.2f}",
            "Profit": "${:,.2f}",
            "Average_Income": "${:,.2f}",
            "Average_Profit": "${:,.2f}",
            "Average_Days_To_Sell": "{:.1f}",
            "Return_on_Cost": "{:.1f}%",
        }
    )

    # Render the formatted acquisition performance table.
    st.dataframe(
        formatted_summary,
        use_container_width=True,
        hide_index=True,
    )

    # ---------------------------------------------------------
    # Metric Definitions
    # ---------------------------------------------------------

    st.caption(
        "Sell-through rate is items with a Sale Date divided by "
        "items in each acquisition-source group. Return on cost "
        "is total profit divided by total acquisition cost."
    )
