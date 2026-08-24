# Data setup

Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the following files in `data/raw/`:

```text
olist_customers_dataset.csv
olist_geolocation_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_order_reviews_dataset.csv
olist_orders_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
product_category_name_translation.csv
```

Raw files are intentionally excluded from Git. The local dataset is approximately 121 MB, and the source is licensed separately under CC BY-NC-SA 4.0.

Validate the download from the repository root:

```bash
python scripts/validate_data.py data/raw
```

The script checks required files, schemas, key uniqueness, relationship integrity, date coverage, missing values, review conflicts, and geolocation duplication.
