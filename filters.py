import pandas as pd
import streamlit as st

FILTER_COLUMNS = [
    ("State", "State"),
    ("Category", "Category"),
    ("Brand", "Brand"),
    ("Method", "Sales method"),
    ("Date Est.", "Estimated era"),
    ("Tagged Size", "Tagged size"),
    ("Acq. From", "Aquisition source"),
]

def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """ Display sidebar filters and return filtered records """

    filtered = df.copy()

    st.sidebar.header("Dashboard Filters")
    st.sidebar.caption(
        "Selections update all dashboard sections"
    )

    # Prefer sale date; fall back to listing date.
    date_column = None

    for candidate in ["Sale Date", "Date Listed"]:
        if (
            candidate in filtered.columns
            and filtered[candidate].notna().any()
        ):
            date_column = candidate
            break

    if date_column:
        dates = filtered[date_column].dropna()

        min_date = dates.min().date()
        max_date = dates.max().date()

        selected_range = st.sidebar.date_input(
            f"Date Range ({date_column})",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="date_filter"
        )

        if(
            isinstance(selected_range, (tuple, list))
            and len(selected_range) == 2
        ):
            start = pd.Timestamp(selected_range[0])
            end = (
                pd.Timestamp(selected_range[1])
                + pd.Timedelta(days=1)
                - pd.Timedelta(microseconds=1)
            )

            # keep records w/ missing dates visible.
            date_mask = (
                filtered[date_column].between(start, end )
                | filtered[date_column].isna()
            )

            filtered = filtered[date_mask]

    for column, label in FILTER_COLUMNS:
        if column not in filtered.columns:
            continue

        options = sorted(
            filtered[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected = st.sidebar.multiselect(
            label,
            options,
            default=[],
            key=f"filter_{column}"
        )

        if selected:
            filtered = filtered[
                filtered[column].astype(str).isin(selected)
            ]

    if st.sidebar.button(
        "Reset filters",
        use_container_width=True,
    ):
        st.session_state.clear()
        st.rerun()

    return filtered