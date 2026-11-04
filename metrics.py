import pandas as pd

def calculate_kpis(df: pd.DataFrame) -> dict:
    """ calculate main business performance metrics """

    income = df["Income"].sum()
    profit = df["Profit"].sum()

    acquisition_cost = (
        df["Acq. Cost"].sum()
        if "Acq. Cost" in df.columns
        else float("nan")
    )

    average_profit = df["Profit"].mean()

    average_income = df["Income"].mean()

    profit_margin = (
        profit / income * 100
        if pd.notna(income) and income != 0
        else float("nan")
    )

    sales_with_dates = (
        int(df["Sale Date"].notna().sum())
        if "Sale Date" in df.columns
        else 0
    )

    return {
        "records": len(df),
        "income": income,
        "profit": profit,
        "average_income": average_income,
        "average_profit": average_profit,
        "profit_margin": profit_margin,
        "acquisition_cost": acquisition_cost,
        "sales_with_dates": sales_with_dates
    }

def aggregate_sales(
        df: pd.DataFrame,
        group_column: str,
) -> pd.DataFrame:
    """ summarize income, profit, and item counts """

    if group_column not in df.columns:
        return pd.DataFrame()

    result = (
        df.groupby(group_column, dropna=False)
        .agg(
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Items=("Profit", "count"),
            Average_Profit=("Profit", "mean")
        )
        .reset_index()
    )

    return result

def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """ Aggregate income and profit by sale month """

    if "Sale Date" not in df.columns:
        return pd.DataFrame()

    dated = df.dropna(subset=["Sale Date"]).copy()

    if dated.empty:
        return pd.DataFrame()

    dated["Month"] = (
        dated["Sale Date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    return (
        dated.groupby("Month", as_index=False)
        .agg(
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Transactions=("Profit", "count")
        )
    )

def top_items(
    df: pd.DataFrame,
    limit: int = 25,
) -> pd.DataFrame:
    """Return the highest-profit inventory records."""

    columns = [
        "ID #",
        "Brand",
        "Category",
        "Description",
        "Date Est.",
        "Tagged Size",
        "Method",
        "State",
        "Income",
        "Profit",
        "Time to Sell",
    ]

    available = [
        column for column in columns
        if column in df.columns
    ]

    if "Profit" not in available:
        return pd.DataFrame()

    return (
        df[available]
        .sort_values(
            "Profit",
            ascending=False,
            na_position="last",
        )
        .head(limit)
    )


def time_to_sell_by_category(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate median selling time by category."""

    required = {"Category", "Time to Sell", "Profit"}

    if not required.issubset(df.columns):
        return pd.DataFrame()

    result = (
        df.groupby("Category", dropna=False)
        .agg(
            Median_Days=("Time to Sell", "median"),
            Items=("Time to Sell", "count"),
            Average_Profit=("Profit", "mean"),
        )
        .reset_index()
        .dropna(subset=["Median_Days"])
        .sort_values("Median_Days")
    )

    return result