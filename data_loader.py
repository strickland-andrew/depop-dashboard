from pathlib import Path

import pandas as pd
import streamlit as st


# -------------------------------------------------------------
# Data Validation: Required Columns
# -------------------------------------------------------------

# Columns that must exist in the Excel worksheet
# for the dashboard to function correctly.
REQUIRED_COLUMNS = [
    "Income",
    "Profit",
    "State",
]


# -------------------------------------------------------------
# Data Types: Date Columns
# -------------------------------------------------------------

# Columns containing dates that need to be converted
# into pandas datetime objects.
DATE_COLUMNS = [
    "Date Listed",
    "Sale Date",
]


# -------------------------------------------------------------
# Data Types: Numeric Columns
# -------------------------------------------------------------

# Financial and numerical columns that need to be converted
# into numeric values for calculations and reporting.
NUMERIC_COLUMNS = [
    "Acq. Cost",
    "List Price",
    "Income",
    "Profit",
    "Time to Sell",
]


# -------------------------------------------------------------
# Data Cleaning: Categorical Columns
# -------------------------------------------------------------

# Text-based columns that need consistent formatting.
# Missing or blank values are replaced with "Unknown".
CATEGORICAL_COLUMNS = [
    "Brand",
    "Category",
    "Description",
    "Date Est.",
    "Tagged Size",
    "Method",
    "State",
    "Acq. From",
]


# -------------------------------------------------------------
# Load and Clean Sales Worksheet
# -------------------------------------------------------------

@st.cache_data
def load_data(file_path: str | Path) -> pd.DataFrame:
    """
    Load and clean the Sales worksheet from an Excel workbook.

    This function:
    - Validates that the workbook exists.
    - Reads the Sales worksheet.
    - Standardizes column names.
    - Converts date columns to datetime format.
    - Converts financial and numerical columns to numeric values.
    - Cleans categorical text columns.
    - Validates the presence of required columns.

    Args:
        file_path: Path to the Excel workbook.

    Returns:
        DataFrame containing the cleaned sales and inventory records.

    Raises:
        FileNotFoundError: If the specified workbook does not exist.
        ValueError: If required columns are missing.
    """

    # ---------------------------------------------------------
    # Validate Workbook Path
    # ---------------------------------------------------------

    # Convert the supplied file path into a Path object.
    file_path = Path(file_path)

    # Stop processing if the workbook cannot be found.
    if not file_path.exists():
        raise FileNotFoundError(
            f"Workbook not found: {file_path}"
        )

    # ---------------------------------------------------------
    # Read Excel Worksheet
    # ---------------------------------------------------------

    # Load the Sales worksheet from the Excel workbook.
    # openpyxl is used as the Excel file-reading engine.
    df = pd.read_excel(
        file_path,
        sheet_name="Sales",
        engine="openpyxl",
    )

    # ---------------------------------------------------------
    # Standardize Column Names
    # ---------------------------------------------------------

    # Convert column names to strings and remove
    # unnecessary whitespace from the beginning and end.
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    # ---------------------------------------------------------
    # Convert Date Columns
    # ---------------------------------------------------------

    # Convert date fields into pandas datetime objects.
    # Invalid or unrecognized date values become NaT.
    for column in DATE_COLUMNS:

        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce",
            )

    # ---------------------------------------------------------
    # Convert Financial and Numeric Columns
    # ---------------------------------------------------------

    # Convert financial and numerical fields into numeric values.
    # Invalid or unrecognized values become NaN.
    for column in NUMERIC_COLUMNS:

        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce",
            )

    # ---------------------------------------------------------
    # Clean Categorical Text Columns
    # ---------------------------------------------------------

    # Standardize categorical text without changing
    # legitimate descriptive values.
    #
    # Processing includes:
    # - Replacing missing values with "Unknown".
    # - Converting values to strings.
    # - Removing leading and trailing whitespace.
    # - Replacing empty strings with "Unknown".
    for column in CATEGORICAL_COLUMNS:

        if column in df.columns:
            df[column] = (
                df[column]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
                .replace("", "Unknown")
            )

    # ---------------------------------------------------------
    # Validate Required Columns
    # ---------------------------------------------------------

    # Identify required columns that are missing
    # from the loaded worksheet.
    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    # Raise an error if any required columns are missing.
    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing)
        )

    # ---------------------------------------------------------
    # Return Cleaned Data
    # ---------------------------------------------------------

    return df
