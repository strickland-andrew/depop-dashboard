
import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import aggregate_sales


US_STATES = set("""
AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA
ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK
OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC
""".split())


def prepare_state_data(df: pd.DataFrame) -> pd.DataFrame:
    """Prepare valid state abbreviations for mapping."""

    if "State" not in df.columns:
        return pd.DataFrame()

    source = df.copy()

    source["State Code"] = (
        source["State"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    source = source[
        source["State Code"].isin(US_STATES)
    ]

    if source.empty:
        return pd.DataFrame()

    return (
        source.groupby("State Code", as_index=False)
        .agg(
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Items=("Profit", "count"),
            Average_Profit=("Profit", "mean"),
        )
    )


def show_geography(df: pd.DataFrame) -> None:
    """Display geographic sales visualizations."""

    st.header("Sales by State")

    st.caption(
        "Map shading represents total income. Hover over "
        "states to inspect income, profit, and item count."
    )

    geo = prepare_state_data(df)

    if geo.empty:
        st.warning(
            "No recognized two-letter US state codes "
            "were found in the filtered records."
        )
        return

    # US choropleth map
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

    fig.update_layout(
        margin=dict(l=0, r=0, t=45, b=0),
        geo=dict(
            showlakes=True,
            lakecolor="white",
        ),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    left, right = st.columns(2)

    # State income ranking
    with left:
        income_data = geo.sort_values(
            "Income",
            ascending=False,
        )

        fig = px.bar(
            income_data,
            x="State Code",
            y="Income",
            hover_data=["Profit", "Items"],
            title="Income by State",
        )

        fig.update_layout(
            xaxis_title="State",
            yaxis_title="Income ($)",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # State income versus profit
    with right:
        fig = px.scatter(
            geo,
            x="Income",
            y="Profit",
            size="Items",
            hover_name="State Code",
            hover_data=["Average_Profit", "Items"],
            title="Income vs. Profit by State",
        )

        fig.update_layout(
            xaxis_title="Income ($)",
            yaxis_title="Profit ($)",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # Detailed table
    st.subheader("State Performance Table")

    display_geo = geo.rename(
        columns={"State Code": "State"}
    ).sort_values(
        "Income",
        ascending=False,
    )

    st.dataframe(
        display_geo,
        use_container_width=True,
        hide_index=True,
    )
