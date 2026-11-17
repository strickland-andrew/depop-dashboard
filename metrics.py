import pandas as pd

# -------------------------------------------------------------
# Key Performance Indicators
# -------------------------------------------------------------

def calculate_kpis(df: pd.DataFrame) -> dict:
    """
    Calculate high-level sales KPIs from sold records.

    Returns a dictionary containing total income, profit,
    acquisition cost, averages, profit margin, and record counts.
    """
    income = df["Income"].sum() if "Income" in df.columns else 0
    profit = df["Profit"].sum() if "Profit" in df.columns else 0

    acquisition_cost = (
        df["Acq. Cost"].sum()
        if "Acq. Cost" in df.columns
        else float("nan")
    )

    average_profit = (
        df["Profit"].mean()
        if "Profit" in df.columns
        else float("nan")
    )

    average_income = (
        df["Income"].mean()
        if "Income" in df.columns
        else float("nan")
    )

    # Avoid division by zero when calculating profit margin.
    profit_margin = (
        profit / income * 100
        if pd.notna(income) and income != 0
        else float("nan")
    )

    return {
        "records": len(df),
        "income": income,
        "profit": profit,
        "average_income": average_income,
        "average_profit": average_profit,
        "profit_margin": profit_margin,
        "acquisition_cost": acquisition_cost,
        "sales_with_dates": (
            int(df["Sale Date"].notna().sum())
            if "Sale Date" in df.columns
            else 0
        ),
    }


# -------------------------------------------------------------
# Sales Aggregation
# -------------------------------------------------------------

def aggregate_sales(
    df: pd.DataFrame,
    group_column: str,
) -> pd.DataFrame:
    """
    Aggregate income and profit by a selected column.

    Returns an empty DataFrame if the grouping column is missing.
    """
    if group_column not in df.columns:
        return pd.DataFrame()

    return (
        df.groupby(group_column, dropna=False)
        .agg(
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Items=("Profit", "count"),
            Average_Profit=("Profit", "mean"),
        )
        .reset_index()
    )


def sales_trend(
    df: pd.DataFrame,
    daily: bool = False,
) -> pd.DataFrame:
    """
    Aggregate sales by day or month.

    Daily aggregation is useful for shorter date presets.
    Monthly aggregation is used for longer reporting periods.
    """
    if "Sale Date" not in df.columns:
        return pd.DataFrame()

    # Exclude records without a valid sale date.
    dated = df.dropna(subset=["Sale Date"]).copy()

    if dated.empty:
        return pd.DataFrame()

    # Create the reporting period used for grouping.
    if daily:
        dated["Period"] = dated["Sale Date"].dt.floor("D")
    else:
        dated["Period"] = (
            dated["Sale Date"]
            .dt.to_period("M")
            .dt.to_timestamp()
        )

    return (
        dated.groupby("Period", as_index=False)
        .agg(
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Transactions=("Profit", "count"),
        )
        .sort_values("Period")
    )


def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """
    Backward-compatible monthly sales aggregation.

    Renames the Period column to Month for older code that
    expects the original monthly_sales output format.
    """
    result = sales_trend(df, daily=False)

    return result.rename(columns={"Period": "Month"})


# -------------------------------------------------------------
# Product Performance
# -------------------------------------------------------------

def top_items(
    df: pd.DataFrame,
    limit: int = 25,
) -> pd.DataFrame:
    """
    Return the highest-profit items, up to the requested limit.

    Only columns available in the input DataFrame are included.
    """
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

    available_columns = [
        column for column in columns
        if column in df.columns
    ]

    # Profit is required to rank items.
    if "Profit" not in available_columns:
        return pd.DataFrame()

    return (
        df[available_columns]
        .sort_values(
            "Profit",
            ascending=False,
            na_position="last",
        )
        .head(limit)
    )


def time_to_sell_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate median selling time and average profit by category.

    When Sale Date is available, only records with a sale date
    are included in the analysis.
    """
    required_columns = {
        "Category",
        "Time to Sell",
        "Profit",
    }

    if not required_columns.issubset(df.columns):
        return pd.DataFrame()

    # Restrict the analysis to sold records when possible.
    sold = (
        df.dropna(subset=["Sale Date"])
        if "Sale Date" in df.columns
        else df
    )

    result = (
        sold.groupby("Category", dropna=False)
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


# -------------------------------------------------------------
# Acquisition Performance
# -------------------------------------------------------------

def acquisition_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize sales and profitability by acquisition source.

    Includes item counts, sell-through rate, acquisition costs,
    income, profit, average performance, and return on cost.
    """
    required_columns = {
        "Acq. From",
        "Sale Date",
        "Acq. Cost",
        "Income",
        "Profit",
        "Time to Sell",
    }

    if not required_columns.issubset(df.columns):
        return pd.DataFrame()

    result = (
        df.groupby("Acq. From", dropna=False)
        .agg(
            Items=("Acq. From", "size"),
            Items_Sold=("Sale Date", "count"),
            Acquisition_Cost=("Acq. Cost", "sum"),
            Income=("Income", "sum"),
            Profit=("Profit", "sum"),
            Average_Income=("Income", "mean"),
            Average_Profit=("Profit", "mean"),
            Average_Days_To_Sell=("Time to Sell", "mean"),
        )
        .reset_index()
    )

    # Percentage of acquired items that have sold.
    result["Sell_Through_Rate"] = (
        result["Items_Sold"] / result["Items"] * 100
    )

    # Avoid division by zero when calculating return on cost.
    result["Return_on_Cost"] = (
        result["Profit"] / result["Acquisition_Cost"] * 100
    ).where(result["Acquisition_Cost"] != 0)

    return result.sort_values(
        "Profit",
        ascending=False,
    )