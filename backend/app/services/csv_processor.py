"""
Handles reading an uploaded CSV of sales data, validating it with Pandas,
and turning each valid row into database records.

Expected CSV columns (header row required):
    date, product_name, category, region, customer_name, customer_email,
    quantity, unit_price, cost_price

- date          : YYYY-MM-DD
- quantity      : whole number > 0
- unit_price    : selling price per unit, > 0
- cost_price    : what it cost the business per unit, >= 0 (used for profit)
"""
import io
import pandas as pd
from sqlalchemy.orm import Session

from app.models.sales import Product, Region, Customer, Sale

REQUIRED_COLUMNS = [
    "date", "product_name", "category", "region",
    "customer_name", "customer_email", "quantity", "unit_price", "cost_price",
]


def process_csv(file_bytes: bytes, db: Session, uploaded_by: int):
    errors: list[str] = []

    try:
        df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception as exc:
        return 0, 0, 0, [f"Could not read CSV file: {exc}"]

    rows_received = len(df)

    # 1. Structural validation: are all the columns we need actually present?
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        return rows_received, 0, rows_received, [
            f"Missing required column(s): {', '.join(missing_cols)}"
        ]

    # 2. Type/value validation using Pandas
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["cost_price"] = pd.to_numeric(df["cost_price"], errors="coerce")

    valid_mask = (
        df["date"].notna()
        & df["product_name"].notna()
        & df["region"].notna()
        & df["quantity"].notna() & (df["quantity"] > 0)
        & df["unit_price"].notna() & (df["unit_price"] >= 0)
        & df["cost_price"].notna() & (df["cost_price"] >= 0)
    )

    invalid_rows = df[~valid_mask]
    for idx in invalid_rows.index:
        errors.append(f"Row {idx + 2}: invalid or missing required values, skipped")

    valid_df = df[valid_mask].copy()

    # 3. Derived columns (this is the "Python does the math" part)
    valid_df["revenue"] = valid_df["quantity"] * valid_df["unit_price"]
    valid_df["profit"] = (valid_df["unit_price"] - valid_df["cost_price"]) * valid_df["quantity"]

    # Small in-memory caches so we don't hit the DB once per row for lookups
    product_cache: dict[str, Product] = {}
    region_cache: dict[str, Region] = {}
    customer_cache: dict[str, Customer] = {}

    def get_or_create_product(name: str, category: str) -> Product:
        key = name.strip().lower()
        if key in product_cache:
            return product_cache[key]
        obj = db.query(Product).filter(Product.name == name).first()
        if not obj:
            obj = Product(name=name.strip(), category=(category or "").strip() or None)
            db.add(obj)
            db.flush()
        product_cache[key] = obj
        return obj

    def get_or_create_region(name: str) -> Region:
        key = name.strip().lower()
        if key in region_cache:
            return region_cache[key]
        obj = db.query(Region).filter(Region.name == name).first()
        if not obj:
            obj = Region(name=name.strip())
            db.add(obj)
            db.flush()
        region_cache[key] = obj
        return obj

    def get_or_create_customer(name: str, email: str, region_id: int) -> Customer | None:
        if not isinstance(name, str) or not name.strip():
            return None
        key = (name.strip().lower(), str(email).strip().lower() if isinstance(email, str) else "")
        if key in customer_cache:
            return customer_cache[key]
        query = db.query(Customer).filter(Customer.name == name)
        obj = query.first()
        if not obj:
            obj = Customer(
                name=name.strip(),
                email=email.strip() if isinstance(email, str) else None,
                region_id=region_id,
            )
            db.add(obj)
            db.flush()
        customer_cache[key] = obj
        return obj

    rows_inserted = 0
    for _, row in valid_df.iterrows():
        try:
            region = get_or_create_region(row["region"])
            product = get_or_create_product(row["product_name"], row.get("category", ""))
            customer = get_or_create_customer(
                row.get("customer_name", ""), row.get("customer_email", ""), region.id
            )

            sale = Sale(
                sale_date=row["date"].date(),
                product_id=product.id,
                region_id=region.id,
                customer_id=customer.id if customer else None,
                quantity=int(row["quantity"]),
                unit_price=float(row["unit_price"]),
                cost_price=float(row["cost_price"]),
                revenue=float(row["revenue"]),
                profit=float(row["profit"]),
                uploaded_by=uploaded_by,
            )
            db.add(sale)
            rows_inserted += 1
        except Exception as exc:
            errors.append(f"Row could not be saved: {exc}")

    db.commit()
    rows_skipped = rows_received - rows_inserted
    return rows_received, rows_inserted, rows_skipped, errors
