import streamlit as st
import plotly.express as px

from metrics import acquisition_summary


def show_acquisition(df):
    st.header("Acquisition Source Analysis")

    summary = acquisition_summary(df)

    if summary.empty:
        st.info("No acquisition source data is available.")
        return

    # Source profitability
    st.subheader("Profit by Acquisition Source")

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

    st.plotly_chart(profit_chart, use_container_width=True)

    # Average profit comparison
    st.subheader("Average Profit per Item")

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

    st.plotly_chart(average_chart, use_container_width=True)

    # Detailed comparison
    st.subheader("Acquisition Source Performance")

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

    st.dataframe(
        summary[display_columns].style.format({
            "Sell_Through_Rate": "{:.1f}%",
            "Acquisition_Cost": "${:,.2f}",
            "Income": "${:,.2f}",
            "Profit": "${:,.2f}",
            "Average_Income": "${:,.2f}",
            "Average_Profit": "${:,.2f}",
            "Average_Days_To_Sell": "{:.1f}",
            "Return_on_Cost": "{:.1f}%",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Return on acquisition cost is calculated as total profit "
        "divided by total acquisition cost. Sell-through rate is "
        "items sold divided by items in the current filtered dataset."
    )