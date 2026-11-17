import pandas as pd
import streamlit as st

FILTER_COLUMNS = [
    ("State", "State"),
    ("Category", "Category"),
    ("Brand", "Brand"),
    ("Method", "Sales method"),
    ("Date Est.", "Estimated era"),
    ("Tagged Size", "Tagged size"),
    ("Acq. From", "Acquisition source"),
]

PRESETS = [
    "Last 7 days",
    "Last 14 days",
    "Last 30 days",
    "Month to date",
    "All Dates",
    "Custom Range",
]


def _preset_range(preset, min_date, max_date):
    today = pd.Timestamp.today().normalize()
    if preset == "Last 7 days":
        start = today - pd.Timedelta(days=6)
        end = today
    elif preset == "Last 14 days":
        start = today - pd.Timedelta(days=13)
        end = today
    elif preset == "Last 30 days":
        start = today - pd.Timedelta(days=29)
        end = today
    elif preset == "Month to date":
        start = today.replace(day=1)
        end = today
    else:
        start, end = min_date, max_date

    # Keep the widget's default inside its permitted data bounds.
# Convert everything to pandas Timestamps before comparing.
    start = pd.Timestamp(start)
    end = pd.Timestamp(end)
    min_date = pd.Timestamp(min_date)
    max_date = pd.Timestamp(max_date)

    start = max(start, min_date)
    end = min(end, max_date)

    # Return Python dates for Streamlit's date_input.
    start = start.date()
    end = end.date()
    if start > end:
        start, end = min_date, max_date
    return (start, end)



def apply_filters(df: pd.DataFrame):
    """Return independently date-filtered sales and inventory datasets."""

    base = df.copy()

    st.sidebar.header("Dashboard Filters")
    st.sidebar.caption(
        "Sales use Sale Date; inventory uses Date Listed."
    )

    # DATE FILTERS FIRST
    available_dates = []

    for col in ("Sale Date", "Date Listed"):
        if col in base.columns:
            dates = pd.to_datetime(
                base[col], errors="coerce"
            ).dropna()
            available_dates.extend(dates.tolist())

    if available_dates:
        all_dates = pd.Series(available_dates)

        min_date = all_dates.min().date()
        max_date = all_dates.max().date()

        preset = st.sidebar.selectbox(
            "Date Preset",
            PRESETS,
            index=4,
            key="date_preset",
        )

        default_range = _preset_range(
            preset, min_date, max_date
        )

        selected_range = st.sidebar.date_input(
            "Date Range",
            value=default_range,
            min_value=min_date,
            max_value=max_date,
            key=f"date_range_{preset.replace(' ', '_')}",
            disabled=(preset == "All Dates"),
        )

        if preset == "All Dates":
            start_date, end_date = min_date, max_date

        elif (
            isinstance(selected_range, (tuple, list))
            and len(selected_range) == 2
        ):
            start_date, end_date = selected_range

        else:
            start_date, end_date = default_range

        # Detect manually selected custom ranges.
        if preset != "All Dates" and (
            isinstance(selected_range, (tuple, list))
            and len(selected_range) == 2
            and tuple(selected_range) != tuple(default_range)
        ):
            preset_for_charts = "Custom Range"
        else:
            preset_for_charts = preset

        start = pd.Timestamp(start_date)
        end = (
            pd.Timestamp(end_date)
            + pd.Timedelta(days=1)
            - pd.Timedelta(microseconds=1)
        )

    else:
        preset_for_charts = "All Dates"
        start = None
        end = None

    # OTHER SIDEBAR FILTERS SECOND
    for column, label in FILTER_COLUMNS:
        if column not in base.columns:
            continue

        options = sorted(
            base[column].dropna().astype(str).unique().tolist()
        )

        selected = st.sidebar.multiselect(
            label,
            options,
            default=[],
            key=f"filter_{column}",
        )

        if selected:
            base = base[
                base[column].astype(str).isin(selected)
            ]

    # SPLIT INTO SALES AND INVENTORY DATASETS
    if start is not None:
        if "Sale Date" in base.columns:
            sale_dates = pd.to_datetime(
                base["Sale Date"], errors="coerce"
            )
            sales = base[
                sale_dates.between(start, end)
            ].copy()
        else:
            sales = base.iloc[0:0].copy()

        if "Date Listed" in base.columns:
            listing_dates = pd.to_datetime(
                base["Date Listed"], errors="coerce"
            )
            inventory = base[
                listing_dates.between(start, end)
            ].copy()
        else:
            inventory = base.iloc[0:0].copy()

    else:
        sales = base.iloc[0:0].copy()
        inventory = base.copy()

    # RESET BUTTON
    if st.sidebar.button(
        "Reset filters",
        use_container_width=True
    ):
        st.session_state.clear()
        st.rerun()

    return sales, inventory, preset_for_charts
