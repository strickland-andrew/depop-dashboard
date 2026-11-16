from pathlib import Path
import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = ["Income", "Profit", "State"]

DATE_COLUMNS = ["Date Listed", "Sale Date"]

NUMERIC_COLUMNS = [
    "Acq. Cost",
    "List Price",
    "Income",
    "Profit",
    "Time to Sell"
]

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

@st.cache_data
def load_data(file_path: str | Path) -> pd.DataFrame:
    """ Load & Clean Sales Worksheet """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Workbook not found {file_path}"
        )

    df = pd.read_excel(
        file_path,
        sheet_name="Sales",
        engine="openpyxl"
    )

    df.columns = (
        df.columns.astype(str).str.strip()
    )

    # convert dates
    for column in DATE_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    # convert financial & numeric vals.
    for column in NUMERIC_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Normalize categorical text w/out changing
    # legitimate descriptive values.
    for column in CATEGORICAL_COLUMNS:
        if column in df.columns:
            df[column] = (
                df[column]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
                .replace("", "Unknown")
            )

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing)
        )

    return df