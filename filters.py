import pandas as pd
import streamlit as st


# -------------------------------------------------------------
# Dashboard Filter Configuration
# -------------------------------------------------------------

# Define the available sidebar filters.
# Each tuple contains:
# 1. The corresponding DataFrame column.
# 2. The user-friendly label displayed in the sidebar.
FILTER_COLUMNS = [
    ("State", "State"),
    ("Category", "Category"),
    ("Brand", "Brand"),
    ("Method", "Sales method"),
    ("Date Est.", "Estimated era"),
    ("Tagged Size", "Tagged size"),
    ("Acq. From", "Acquisition source"),
]


# -------------------------------------------------------------
# Available Date Presets
# -------------------------------------------------------------

# Predefined reporting periods available to dashboard users.
PRESETS = [
    "Last 7 days",
    "Last 14 days",
    "Last 30 days",
    "Month to date",
    "All Dates",
    "Custom Range",
]


# -------------------------------------------------------------
# Calculate Date Range for Selected Preset
# -------------------------------------------------------------

def _preset_range(preset, min_date, max_date):
    """
    Calculate the default date range for a selected preset.

    Supported presets include:
    - Last 7 days.
    - Last 14 days.
    - Last 30 days.
    - Month to date.
    - All Dates.
    - Custom Range.

    The calculated dates are restricted to the available
    date boundaries found in the source dataset.

    Args:
        preset: Selected dashboard date preset.
        min_date: Earliest available date in the dataset.
        max_date: Latest available date in the dataset.

    Returns:
        Tuple containing the starting and ending Python dates.
    """

    # Normalize today's date by removing the time component.
    today = pd.Timestamp.today().normalize()

    # ---------------------------------------------------------
    # Determine Default Date Range
    # ---------------------------------------------------------

    if preset == "Last 7 days":

        # Include today and the previous six calendar days.
        start = today - pd.Timedelta(days=6)
        end = today

    elif preset == "Last 14 days":

        # Include today and the previous thirteen calendar days.
        start = today - pd.Timedelta(days=13)
        end = today

    elif preset == "Last 30 days":

        # Include today and the previous twenty-nine calendar days.
        start = today - pd.Timedelta(days=29)
        end = today

    elif preset == "Month to date":

        # Start on the first day of the current month.
        start = today.replace(day=1)
        end = today

    else:

        # All Dates and Custom Range initially use the
        # complete available dataset date range.
        start = min_date
        end = max_date

    # ---------------------------------------------------------
    # Restrict Dates to Available Dataset Boundaries
    # ---------------------------------------------------------

    # Convert all values to pandas Timestamps before comparing.
    start = pd.Timestamp(start)
    end = pd.Timestamp(end)
    min_date = pd.Timestamp(min_date)
    max_date = pd.Timestamp(max_date)

    # Prevent the default date range from extending
    # beyond the earliest and latest available records.
    start = max(start, min_date)
    end = min(end, max_date)

    # Convert timestamps into Python date objects
    # for compatibility with Streamlit's date_input widget.
    start = start.date()
    end = end.date()

    # Ensure the starting date does not exceed the ending date.
    if start > end:
        start = min_date.date()
        end = max_date.date()

    return start, end


# -------------------------------------------------------------
# Apply Dashboard Filters
# -------------------------------------------------------------

def apply_filters(df: pd.DataFrame):
    """
    Apply sidebar filters and independently separate
    sales records from inventory records.

    This function:
    - Creates a copy of the original DataFrame.
    - Determines available date boundaries.
    - Provides predefined and custom date selection.
    - Applies categorical sidebar filters.
    - Filters sales using Sale Date.
    - Filters inventory using Date Listed.
    - Provides an option to reset all dashboard filters.

    Args:
        df: Cleaned DataFrame containing sales and inventory records.

    Returns:
        Tuple containing:
        - sales: Records filtered by Sale Date.
        - inventory: Records filtered by Date Listed.
        - preset_for_charts: Selected date preset or Custom Range.

    Notes:
        Sales and inventory use separate date columns but share
        the selected date range and categorical filters.
    """

    # ---------------------------------------------------------
    # Initialize Filtered Dataset
    # ---------------------------------------------------------

    # Create a copy so the original DataFrame remains unchanged.
    base = df.copy()

    # Display the dashboard filter section in the sidebar.
    st.sidebar.header("Dashboard Filters")

    # Explain which date columns control each reporting view.
    st.sidebar.caption(
        "Sales use Sale Date; inventory uses Date Listed."
    )

    # ---------------------------------------------------------
    # Date Filters: Determine Available Date Boundaries
    # ---------------------------------------------------------

    # Collect valid dates from both sales and inventory records.
    # These dates determine the available dashboard date range.
    available_dates = []

    for column in ("Sale Date", "Date Listed"):

        if column in base.columns:

            # Convert values to datetime and exclude invalid dates.
            dates = pd.to_datetime(
                base[column],
                errors="coerce",
            ).dropna()

            # Add valid dates to the combined date collection.
            available_dates.extend(
                dates.tolist()
            )

    # ---------------------------------------------------------
    # Date Filters: Display Date Selection Widgets
    # ---------------------------------------------------------

    if available_dates:

        # Combine available dates into a pandas Series.
        all_dates = pd.Series(available_dates)

        # Determine the earliest and latest available dates.
        min_date = all_dates.min().date()
        max_date = all_dates.max().date()

        # Display the date preset selection widget.
        preset = st.sidebar.selectbox(
            "Date Preset",
            PRESETS,
            index=4,
            key="date_preset",
        )

        # Calculate the default date range for the selected preset.
        default_range = _preset_range(
            preset,
            min_date,
            max_date,
        )

        # Display the date range selector.
        # The widget is disabled when All Dates is selected.
        selected_range = st.sidebar.date_input(
            "Date Range",
            value=default_range,
            min_value=min_date,
            max_value=max_date,
            key=f"date_range_{preset.replace(' ', '_')}",
            disabled=(preset == "All Dates"),
        )

        # -----------------------------------------------------
        # Determine Selected Start and End Dates
        # -----------------------------------------------------

        if preset == "All Dates":

            # Use the complete available date range.
            start_date, end_date = min_date, max_date

        elif (
            isinstance(selected_range, (tuple, list))
            and len(selected_range) == 2
        ):

            # Use the dates selected by the user.
            start_date, end_date = selected_range

        else:

            # Fall back to the preset's default range
            # when a complete date range has not been selected.
            start_date, end_date = default_range

        # -----------------------------------------------------
        # Detect Manually Selected Custom Date Ranges
        # -----------------------------------------------------

        # Compare the selected dates against the preset defaults.
        # If they differ, classify the selection as Custom Range.
        if preset != "All Dates" and (
            isinstance(selected_range, (tuple, list))
            and len(selected_range) == 2
            and tuple(selected_range) != tuple(default_range)
        ):

            preset_for_charts = "Custom Range"

        else:

            # Preserve the selected preset for chart calculations.
            preset_for_charts = preset

        # -----------------------------------------------------
        # Convert Dates into Inclusive Timestamp Boundaries
        # -----------------------------------------------------

        # Convert the selected starting date into a timestamp.
        start = pd.Timestamp(start_date)

        # Extend the ending date to the final microsecond
        # so that records occurring at any time on that date
        # are included in the selected range.
        end = (
            pd.Timestamp(end_date)
            + pd.Timedelta(days=1)
            - pd.Timedelta(microseconds=1)
        )

    else:

        # Handle datasets without any valid dates.
        preset_for_charts = "All Dates"
        start = None
        end = None

    # ---------------------------------------------------------
    # Apply Additional Sidebar Filters
    # ---------------------------------------------------------

    # Apply categorical filters before separating sales
    # and inventory so both datasets use the same selections.
    for column, label in FILTER_COLUMNS:

        # Skip filters when the corresponding column is missing.
        if column not in base.columns:
            continue

        # Generate sorted, unique filter options.
        options = sorted(
            base[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        # Display a multiselect widget for the current column.
        selected = st.sidebar.multiselect(
            label,
            options,
            default=[],
            key=f"filter_{column}",
        )

        # Apply the selected values when the user makes a selection.
        if selected:

            base = base[
                base[column].astype(str).isin(selected)
            ]

    # ---------------------------------------------------------
    # Split Data into Sales and Inventory Datasets
    # ---------------------------------------------------------

    if start is not None:

        # -----------------------------------------------------
        # Sales Dataset: Filter by Sale Date
        # -----------------------------------------------------

        if "Sale Date" in base.columns:

            # Convert Sale Date values to datetime.
            sale_dates = pd.to_datetime(
                base["Sale Date"],
                errors="coerce",
            )

            # Keep records with Sale Dates inside the selected range.
            # Records without valid Sale Dates are excluded.
            sales = base[
                sale_dates.between(start, end)
            ].copy()

        else:

            # Return an empty DataFrame if Sale Date is unavailable.
            sales = base.iloc[0:0].copy()

        # -----------------------------------------------------
        # Inventory Dataset: Filter by Date Listed
        # -----------------------------------------------------

        if "Date Listed" in base.columns:

            # Convert Date Listed values to datetime.
            listing_dates = pd.to_datetime(
                base["Date Listed"],
                errors="coerce",
            )

            # Keep records with listing dates inside the selected range.
            # Unsold items are included when their listing dates match.
            inventory = base[
                listing_dates.between(start, end)
            ].copy()

        else:

            # Return an empty DataFrame if Date Listed is unavailable.
            inventory = base.iloc[0:0].copy()

    else:

        # When no valid dates exist anywhere in the source data,
        # return empty sales and retain the available inventory.
        sales = base.iloc[0:0].copy()
        inventory = base.copy()

    # ---------------------------------------------------------
    # Reset Dashboard Filters
    # ---------------------------------------------------------

    # Provide a button to clear the current filter selections.
    if st.sidebar.button(
        "Reset filters",
        use_container_width=True,
    ):

        # Clear stored widget selections and other session state.
        st.session_state.clear()

        # Rerun the application using the default filter settings.
        st.rerun()

    # ---------------------------------------------------------
    # Return Filtered Datasets
    # ---------------------------------------------------------

    return (
        sales,
        inventory,
        preset_for_charts,
    )