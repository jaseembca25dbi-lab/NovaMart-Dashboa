# NovaMart Streamlit Dashboard Version 2

An interactive Streamlit dashboard for analyzing NovaMart regional sales performance, monthly trends, profit margins, and month-over-month growth.

## Features
- **Regional Performance & Monthly Trend**: Filter by region and month range.
- **KPI Cards**: Total Sales, Total Profit, and Regions Covered.
- **Interactive Charts**:
  - Sales by Region (Bar Chart)
  - Monthly Sales Trend by Region (Plotly Line Chart)
  - Cumulative Sales Over Time (Area Chart)
  - Average Profit Margin % by Region (Matplotlib Bar Chart)
- **Region x Category Pivot Table**: Summary table of sales.
- **Month-over-Month Growth Analysis**: Automated NumPy alerts for sales drops.
- **Filtered Data Export**: Download current filtered data as a CSV file.

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Data Preparation (Optional)
```bash
jupyter nbconvert --execute --inplace 01_data_prep.ipynb
```

### 3. Launch Dashboard
```bash
streamlit run dashboard.py
```
