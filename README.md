<img src="gus_bus_vtg_logo.png" width="300">

# Depop Sales Dashboard

An interactive Python dashboard for resale business analysis.

## Features

- Business KPIs
- Monthly income and profit trends
- Profit by category
- Sales method comparisons
- US sales-by-state map
- State income and profitability comparisons
- Top brands by profit
- Inventory distribution by estimated era
- Time-to-sell analysis
- Highest-profit items
- Interactive sidebar filters
- Filtered data table and CSV download

## Requirements

- Python 3.10 or newer
- Depop.xlsx with a worksheet named Sales

## Installation on Windows

Open PowerShell in this directory.

### 1. Create a virtual environment

```powershell
py -m venv .venv
```

### 2. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Launch the application

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Project Modules

- app.py: Application entry point and page layout
- data_loader.py: Excel loading and data preparation
- metrics.py: Business calculations and aggregations
- filters.py: Interactive sidebar filters
- charts/overview.py: Sales performance charts
- charts/geography.py: Geographic analysis
- charts/products.py: Product and inventory analysis

## Updating the Workbook

Add .xlsx file to base directory with an updated workbook that retains
the Sales worksheet and the expected column names.

Required columns:
- Income
- Profit
- State

Other charts depend on additional optional columns.

## Notes

The dashboard uses the workbook's recorded Income and
Profit values. It is an analytical tool, not an accounting
or tax preparation system.
