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
        dates = pd.to_datetime(
            filtered[date_column],
            errors="coerce"
        ).dropna()

        min_date = dates.min().date()
        max_date = dates.max().date()
        today = pd.Timestamp.today().date()

        st.sidebar.subheader("Date Filters")

        # Quick date presets
        date_preset = st.sidebar.selectbox(
            "Quick Date Selection",
            [
                "All Dates",
                "Last 7 Days",
                "Last 14 Days",
                "Last 30 Days",
                "Month to Date",
                "Custom Range"
            ],
            index=0,
            key="date_preset"
        )

        # Calculate preset date ranges
        if date_preset == "Last 7 Days":
            preset_start = today - pd.Timedelta(days=6)
            preset_end = today

        elif date_preset == "Last 14 Days":
            preset_start = today - pd.Timedelta(days=13)
            preset_end = today

        elif date_preset == "Last 30 Days":
            preset_start = today - pd.Timedelta(days=29)
            preset_end = today

        elif date_preset == "Month to Date":
            preset_start = today.replace(day=1)
            preset_end = today

        else:
            preset_start = min_date
            preset_end = max_date

        # Keep the date range within available dataset dates.
        preset_start = max(preset_start, min_date)
        preset_end = min(preset_end, max_date)

        if preset_start > preset_end:
            preset_start = max_date
            preset_end = max_date

        # Existing selectable calendar remains available.
        selected_range = st.sidebar.date_input(
            f"Date Range ({date_column})",
            value=(preset_start, preset_end),
            min_value=min_date,
            max_value=max_date,
            key=f"date_filter_{date_preset}"
        )

        # Apply selected calendar range
        if (
            isinstance(selected_range, (tuple, list))
            and len(selected_range) == 2
        ):
            start = pd.Timestamp(selected_range[0])
            end = (
                pd.Timestamp(selected_range[1])
                + pd.Timedelta(days=1)
                - pd.Timedelta(microseconds=1)
            )

            date_values = pd.to_datetime(
                filtered[date_column],
                errors="coerce"
            )

            date_mask = (
                date_values.between(start, end)
                | date_values.isna()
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