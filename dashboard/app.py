import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.title("E-Commerce Sales & Customer Insights Dashboard")
st.markdown("### Sales Performance & Customer Insights")
# Get project root folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load datasets
orders = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_orders_dataset.csv"))
customers = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_customers_dataset.csv"))
order_items = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_order_items_dataset.csv"))
products = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_products_dataset.csv"))

orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])

sales = pd.merge(orders, customers, on='customer_id')
sales = pd.merge(sales, order_items, on='order_id')
sales = pd.merge(sales, products, on='product_id')

sales['revenue'] = sales['price'] + sales['freight_value']

total_revenue = sales['revenue'].sum()
total_orders = sales['order_id'].nunique()
total_customers = sales['customer_id'].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("Total Revenue", f"${total_revenue:,.0f}")
col2.metric("Total Orders", total_orders)
col3.metric("Total Customers", total_customers)
# Monthly Revenue Trend Chart
sales['order_month'] = sales['order_purchase_timestamp'].dt.to_period('M').astype(str)

monthly_sales = sales.groupby('order_month')['revenue'].sum().reset_index()

fig_monthly = px.line(monthly_sales, x='order_month', y='revenue',
                      title="Monthly Revenue Trend")

st.plotly_chart(fig_monthly)

# Top Cities by Revenue
top_cities = sales.groupby('customer_city')['revenue'].sum().reset_index()

top_cities = top_cities.sort_values(by='revenue', ascending=False).head(10)

fig_cities = px.bar(top_cities, x='customer_city', y='revenue',
                    title="Top 10 Cities by Revenue")

st.plotly_chart(fig_cities)

# Top Products by Revenue
top_products = sales.groupby('product_id')['revenue'].sum().reset_index()

top_products = top_products.sort_values(by='revenue', ascending=False).head(10)

fig_products = px.bar(top_products, x='product_id', y='revenue',
                      title="Top 10 Products by Revenue")

st.plotly_chart(fig_products)

st.sidebar.header("Filters")

# Date range filter
min_date = sales['order_purchase_timestamp'].min()
max_date = sales['order_purchase_timestamp'].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date]
)

# City filter
cities = sales['customer_city'].dropna().unique()
selected_cities = st.sidebar.multiselect(
    "Select Cities",
    options=sorted(cities),
    default=sorted(cities)[:5]
)

# Apply date filter
if len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    sales = sales[
        (sales['order_purchase_timestamp'] >= start_date) &
        (sales['order_purchase_timestamp'] <= end_date)
    ]

# Apply city filter
if selected_cities:
    sales = sales[sales['customer_city'].isin(selected_cities)]


