# Text to SQL Project

A polished Streamlit web app that turns plain English requests into SQL queries.

## What it does

- Accepts natural language such as `show all customers from Delhi`
- Detects tables, columns, filters, aggregates, sorting, limits, and joins
- Produces a SQL query for a sample SQLite-style schema
- Runs in a Streamlit browser UI

## Project structure

- `app.py` - Streamlit app
- `translator.py` - text-to-SQL engine
- `schema.json` - sample database schema used by the translator
- `requirements.txt` - Python dependencies

## Install

```bash
pip install -r requirements.txt
```

## Run it

```bash
streamlit run app.py
```

Then open the local Streamlit URL shown in your terminal, usually `http://localhost:8501`

## Database name

The sample database name is `shop_db`.

This is just the identifier for the demo schema used by the app. It contains:
- `customers`
- `orders`
- `products`
- `order_items`

## Example prompts

- `show all customers`
- `show customers from Delhi`
- `count orders`
- `total amount of orders`
- `average amount of orders by customer_id`
- `top 5 products by price`
- `show orders where status is shipped`
- `show customer names with order amounts`
- `show orders with customer names`
- `show products with order quantities`
- `show customer names with product names`

## Query types included

- Basic `SELECT`
- `WHERE` filters
- `ORDER BY`
- `LIMIT`
- Aggregates like `COUNT`, `SUM`, `AVG`, `MAX`, `MIN`
- `GROUP BY`
- Multi-table `JOIN` queries using schema relationships

## Notes

- This is a starter project focused on understandable, editable logic.
- The translator is schema-aware, but rule-based rather than model-based.
- You can expand `schema.json` and the rules in `translator.py` for your own dataset.
- The app includes a command library tab so you can try many prompt styles quickly.
- The schema guide explains the database name, tables, and join relationships.
