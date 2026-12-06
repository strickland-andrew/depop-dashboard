import pandas as pd
import plotly.express as px
import streamlit as st


# -------------------------------------------------------------
# US State Codes
# -------------------------------------------------------------

# Set of valid two-letter US state abbreviations.
# DC is included for Washington, D.C.
US_STATES = set("""
    AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA
    ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OK OH
    OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC
""".split())


# -------------------------------------------------------------
# Prepare State-Level Sales Data
# -------------------------------------------------------------

def prepare_state_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare sales data grouped by US state.

    This function:
    - Validates that the State column exists.
    - Standardizes state abbreviations.
    - Filters out unrecognized state codes.
    - Calculates income, profit, item count, and average profit
      for each state.

    Args:
        df: DataFrame containing sales records.

    Returns:
        DataFrame containing aggregated sales metrics by state.
    """

    # Check whether the required State column exists.
    if "State" not in df.columns:
        return pd.DataFrame()

    # Create a copy to avoid modifying the original DataFrame.
    source = df.copy()

    # Standardize state codes by removing extra whitespace
    # and converting all abbreviations to uppercase.
    source["State Code"] = (
        source["State"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # Keep only records with recognized US state abbreviations.
    source = source[source["State Code"].isin(US_STATES)]

    # Return an empty DataFrame if no valid state records remain.
    if source.empty:
        return pd.DataFrame()

    # Group sales records by state and calculate performance metrics.
    state_summary = (
        source.groupby("State Code", as_index=False)
        .agg(
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Items=("Profit", "count"),
            Average_Profit=("Profit", "mean"),
        )
    )

    return state_summary


# -------------------------------------------------------------
# Display Geography Analysis
# -------------------------------------------------------------

def show_geography(sales_df: pd.DataFrame) -> None:
    """
    Display geographic sales performance across US states.

    Includes:
    - A US choropleth map showing total income by state.
    - A bar chart comparing income by state.
    - A scatter plot comparing income and profit.
    - A detailed state performance table.

    Args:
        sales_df: DataFrame containing sold inventory records.

    Returns:
        None
    """

    # ---------------------------------------------------------
    # Page Header and Description
    # ---------------------------------------------------------

    st.header("Sales by State")

    st.caption(
        "All figures are based on items sold within the "
        "selected Sale Date range."
    )

    # ---------------------------------------------------------
    # Prepare Geographic Sales Data
    # ---------------------------------------------------------

    # Generate state-level sales metrics.
    geo = prepare_state_data(sales_df)

    # Display a warning if no valid state data is available.
    if geo.empty:
        st.warning(
            "No recognized two-letter US state codes were found "
            "in the selected sales."
        )
        return

    # ---------------------------------------------------------
    # Chart 1: US Sales Income Map
    # ---------------------------------------------------------

    # Create a choropleth map showing total income by state.
    # Darker shades represent higher income.
    fig = px.choropleth(
        geo,
        locations="State Code",
        locationmode="USA-states",
        scope="usa",
        color="Income",
        hover_name="State Code",
        hover_data={
            "Income": ":$,.2f",
            "Profit": ":$,.2f",
            "Items": True,
            "Average_Profit": ":$,.2f",
            "State Code": False,
        },
        color_continuous_scale="Blues",
        title="Total Income by State",
    )

    # Adjust map spacing and display state lakes with a white fill.
    fig.update_layout(
        margin=dict(l=0, r=0, t=45, b=0),
        geo=dict(
            showlakes=True,
            lakecolor="white",
        ),
    )

    # Display the geographic sales map.
    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    # ---------------------------------------------------------
    # Charts 2 and 3: State Sales Comparisons
    # ---------------------------------------------------------

    # Create two side-by-side chart columns.
    left, right = st.columns(2)

    # ---------------------------------------------------------
    # Chart 2: Income by State
    # ---------------------------------------------------------

    with left:

        # Sort states from highest to lowest income.
        income_data = geo.sort_values(
            "Income",
            ascending=False,
        )

        # Create a bar chart comparing total income by state.
        fig = px.bar(
            income_data,
            x="State Code",
            y="Income",
            hover_data=["Profit", "Items"],
            title="Income by State",
        )

        # Label the chart axes.
        fig.update_layout(
            xaxis_title="State",
            yaxis_title="Income ($)",
        )

        # Display the income comparison chart.
        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # ---------------------------------------------------------
    # Chart 3: Income vs. Profit by State
    # ---------------------------------------------------------

    with right:

        # Create a scatter plot comparing total income and profit.
        # Bubble size represents the number of items sold.
        fig = px.scatter(
            geo,
            x="Income",
            y="Profit",
            size="Items",
            hover_name="State Code",
            hover_data=[
                "Average_Profit",
                "Items",
            ],
            title="Income vs. Profit by State",
        )

        # Label the chart axes.
        fig.update_layout(
            xaxis_title="Income ($)",
            yaxis_title="Profit ($)",
        )

        # Display the income and profit comparison chart.
        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # ---------------------------------------------------------
    # State Performance Table
    # ---------------------------------------------------------

    st.subheader("State Performance Table")

    # Rename State Code to State for a cleaner table heading.
    # Sort states by total income in descending order.
    display_geo = (
        geo.rename(columns={"State Code": "State"})
        .sort_values("Income", ascending=False)
    )

    # Display the state-level performance summary.
    st.dataframe(
        display_geo,
        use_container_width=True,
        hide_index=True,
    )