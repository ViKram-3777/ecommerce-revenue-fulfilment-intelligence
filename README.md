# E-Commerce Revenue & Fulfilment Intelligence

## Project Overview
An end-to-end Data Analytics project focused on analyzing e-commerce sales performance, product categories, delivery efficiency, and customer satisfaction using the Brazilian Olist e-commerce dataset.

The project analyzes 100K+ orders to identify business trends and generate actionable insights through SQL, Python, and Power BI.

## Tools & Technologies
- **Python:** Data inspection, cleaning, and analysis
- **DuckDB SQL:** Data querying and business analysis
- **Power BI:** Interactive dashboard and KPI visualization
- **Microsoft Excel:** Data inspection

## Business Objectives
- Analyze overall e-commerce sales performance.
- Identify top-performing product categories.
- Evaluate order delivery performance.
- Understand the relationship between delivery delays and customer satisfaction.
- Build an interactive business intelligence dashboard.

## Key Findings
- Analyzed more than 99K e-commerce orders.
- Identified an 8.11% late-delivery rate.
- Average delivery time was approximately 12.50 days.
- Late deliveries received an average review score of 2.57, compared with 4.29 for on-time or early deliveries.
- Identified top-performing product categories based on merchandise value.

## Power BI Dashboard

![E-Commerce Power BI Dashboard](dashboard.png)

The interactive dashboard includes:

1. **KPI Cards:** Merchandise Value, Delivered Orders, Items Sold, and Average Delivery Days.
2. **Monthly Merchandise Value:** Monthly sales performance trends.
3. **Top 10 Product Categories:** Categories ranked by merchandise value.
4. **Delivery Status vs Customer Satisfaction:** Comparison of customer review scores by delivery status.
5. **Business Insight:** Highlights the association between late deliveries and lower customer satisfaction.

## Skills Demonstrated
- Data Cleaning and Validation
- Exploratory Data Analysis (EDA)
- SQL Queries and Aggregations
- Business Intelligence
- KPI Development
- Data Visualization
- Business Insight Generation

## Conclusion
This project demonstrates practical data analytics skills by transforming raw e-commerce data into meaningful business insights and an interactive Power BI dashboard.


## Installation & Setup

### Requirements
- Python 3.10 or later
- DuckDB
- Pandas

### Install Dependencies

```bash
pip install -r requirements.txt



## Project Structure

```text
ecommerce-revenue-fulfilment-intelligence/
│
├── dashboard.png
├── ecommerce_revenue_fulfilment_dashboard.pbix
├── README.md
├── requirements.txt
│
├── sql/
│   ├── README.md
│   └── analysis_queries.sql
│
├── python/
│   ├── README.md
│   └── data_analysis.py
│
└── outputs/
    ├── monthly_performance.csv
    ├── category_performance.csv
    ├── delivery_performance.csv
    └── delivery_review_summary.csv
```

**Note:** The DuckDB database is stored locally and excluded from GitHub.


## Dataset Source

This project uses the Brazilian E-Commerce Public Dataset by Olist.

- Dataset provider: Olist
- Source: Olist Brazilian E-Commerce Dataset on Kaggle
- Coverage: Approximately 100K e-commerce orders from 2016–2018.

The dataset includes customer, order, payment, product, seller, delivery, and review information.

The original dataset is used for educational and portfolio analysis purposes.


