#!/usr/bin/env python3
"""Validate the raw Olist files used by the Power BI portfolio project."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


EXPECTED_COLUMNS = {
    "olist_customers_dataset.csv": {
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    },
    "olist_geolocation_dataset.csv": {
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state",
    },
    "olist_order_items_dataset.csv": {
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
    },
    "olist_order_payments_dataset.csv": {
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
    },
    "olist_order_reviews_dataset.csv": {
        "review_id",
        "order_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp",
    },
    "olist_orders_dataset.csv": {
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    },
    "olist_products_dataset.csv": {
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    },
    "olist_sellers_dataset.csv": {
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    },
    "product_category_name_translation.csv": {
        "product_category_name",
        "product_category_name_english",
    },
}


def check(condition: bool, message: str, errors: list[str]) -> None:
    marker = "PASS" if condition else "FAIL"
    print(f"[{marker}] {message}")
    if not condition:
        errors.append(message)


def load_files(data_dir: Path, errors: list[str]) -> dict[str, pd.DataFrame]:
    frames: dict[str, pd.DataFrame] = {}
    for name, required_columns in EXPECTED_COLUMNS.items():
        path = data_dir / name
        check(path.is_file(), f"Required file exists: {name}", errors)
        if not path.is_file():
            continue
        frame = pd.read_csv(path)
        frames[name] = frame
        missing = sorted(required_columns - set(frame.columns))
        check(not missing, f"Schema is valid for {name}; missing={missing}", errors)
        print(
            f"       rows={len(frame):,} columns={len(frame.columns)} "
            f"exact_duplicates={frame.duplicated().sum():,}"
        )
    return frames


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("data_dir", type=Path, help="Directory containing the nine raw CSV files")
    args = parser.parse_args()
    errors: list[str] = []
    frames = load_files(args.data_dir, errors)

    if len(frames) != len(EXPECTED_COLUMNS):
        print(f"\nValidation stopped: {len(errors)} required-file or schema error(s).")
        return 1

    customers = frames["olist_customers_dataset.csv"]
    geolocation = frames["olist_geolocation_dataset.csv"]
    items = frames["olist_order_items_dataset.csv"]
    payments = frames["olist_order_payments_dataset.csv"]
    reviews = frames["olist_order_reviews_dataset.csv"]
    orders = frames["olist_orders_dataset.csv"]
    products = frames["olist_products_dataset.csv"]
    sellers = frames["olist_sellers_dataset.csv"]

    print("\nKey checks")
    check(orders["order_id"].is_unique, "Orders have a unique order_id", errors)
    check(customers["customer_id"].is_unique, "Customers have a unique customer_id", errors)
    check(products["product_id"].is_unique, "Products have a unique product_id", errors)
    check(sellers["seller_id"].is_unique, "Sellers have a unique seller_id", errors)

    print("\nRelationship checks")
    checks = [
        ("Order items -> orders", items["order_id"], orders["order_id"]),
        ("Payments -> orders", payments["order_id"], orders["order_id"]),
        ("Reviews -> orders", reviews["order_id"], orders["order_id"]),
        ("Orders -> customers", orders["customer_id"], customers["customer_id"]),
        ("Order items -> products", items["product_id"], products["product_id"]),
        ("Order items -> sellers", items["seller_id"], sellers["seller_id"]),
    ]
    for label, child, parent in checks:
        orphan_count = int((~child.isin(parent)).sum())
        check(orphan_count == 0, f"{label} has {orphan_count:,} orphan rows", errors)

    print("\nAnalytical warnings")
    repeated_reviews = len(reviews) - reviews["order_id"].nunique()
    conflicting_reviews = int(reviews.groupby("order_id")["review_score"].nunique().gt(1).sum())
    geo_exact_duplicates = int(geolocation.duplicated().sum())
    unique_geo_zips = geolocation["geolocation_zip_code_prefix"].nunique()
    customer_identities = customers["customer_unique_id"].nunique()
    missing_categories = int(products["product_category_name"].isna().sum())
    geo_counts = geolocation.groupby("geolocation_zip_code_prefix").size()
    expanded_customer_rows = int(
        customers["customer_zip_code_prefix"].map(geo_counts).fillna(0).sum()
    )

    print(f"[INFO] Review rows beyond distinct reviewed orders: {repeated_reviews:,}")
    print(f"[INFO] Orders with conflicting review scores: {conflicting_reviews:,}")
    print(f"[INFO] Exact duplicate geolocation rows: {geo_exact_duplicates:,}")
    print(f"[INFO] Unique geolocation postal prefixes: {unique_geo_zips:,}")
    print(f"[INFO] Customer identities by customer_unique_id: {customer_identities:,}")
    print(f"[INFO] Products with missing category: {missing_categories:,}")
    print(f"[INFO] Potential raw customer-geolocation join rows: {expanded_customer_rows:,}")

    purchase_dates = pd.to_datetime(orders["order_purchase_timestamp"], errors="coerce")
    print(
        "[INFO] Purchase timestamp coverage: "
        f"{purchase_dates.min()} through {purchase_dates.max()}"
    )

    review_copy = reviews.drop_duplicates().copy()
    review_copy["review_creation_date"] = pd.to_datetime(
        review_copy["review_creation_date"], errors="coerce"
    )
    review_copy["review_answer_timestamp"] = pd.to_datetime(
        review_copy["review_answer_timestamp"], errors="coerce"
    )
    selected_reviews = (
        review_copy.sort_values(
            ["order_id", "review_answer_timestamp", "review_creation_date", "review_id"]
        )
        .drop_duplicates("order_id", keep="last")
        [["order_id", "review_score"]]
    )
    baseline = orders.merge(selected_reviews, on="order_id", how="left")
    baseline["actual_delivery"] = pd.to_datetime(
        baseline["order_delivered_customer_date"], errors="coerce"
    )
    baseline["estimated_delivery"] = pd.to_datetime(
        baseline["order_estimated_delivery_date"], errors="coerce"
    )
    baseline["is_late"] = baseline["actual_delivery"].gt(baseline["estimated_delivery"])
    reviewed = baseline["review_score"].notna()
    comparable = reviewed & baseline["actual_delivery"].notna() & baseline["estimated_delivery"].notna()
    late_reviewed = baseline[comparable & baseline["is_late"]]
    on_time_reviewed = baseline[comparable & ~baseline["is_late"]]

    print("\nReference metric baseline")
    print(f"[INFO] Orders: {baseline['order_id'].nunique():,}")
    print(f"[INFO] Delivered-status orders: {(baseline['order_status'] == 'delivered').sum():,}")
    print(f"[INFO] Reviewed orders: {reviewed.sum():,}")
    print(f"[INFO] Negative reviewed orders (score <= 2): {(baseline['review_score'].le(2) & reviewed).sum():,}")
    print(f"[INFO] Negative-review rate: {baseline.loc[reviewed, 'review_score'].le(2).mean():.2%}")
    print(f"[INFO] Late negative-review rate: {late_reviewed['review_score'].le(2).mean():.2%}")
    print(f"[INFO] On-time negative-review rate: {on_time_reviewed['review_score'].le(2).mean():.2%}")

    if errors:
        print(f"\nValidation failed with {len(errors)} error(s).")
        return 1
    print("\nValidation passed. Review the informational warnings before modeling.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
