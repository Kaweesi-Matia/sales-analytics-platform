"""
All the SQL aggregation queries that power the dashboard.
Written with SQLAlchemy's query builder, which generates real SQL
(GROUP BY, SUM, date-truncation, JOINs) under the hood.
"""
from datetime import date
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.sales import Sale, Product, Region, Customer


def _apply_filters(query, start_date: date | None, end_date: date | None,
                    product_id: int | None, region_id: int | None):
    if start_date:
        query = query.filter(Sale.sale_date >= start_date)
    if end_date:
        query = query.filter(Sale.sale_date <= end_date)
    if product_id:
        query = query.filter(Sale.product_id == product_id)
    if region_id:
        query = query.filter(Sale.region_id == region_id)
    return query


def get_summary(db: Session, **filters):
    query = db.query(
        func.coalesce(func.sum(Sale.revenue), 0).label("total_revenue"),
        func.coalesce(func.sum(Sale.profit), 0).label("total_profit"),
        func.count(Sale.id).label("total_orders"),
        func.coalesce(func.sum(Sale.quantity), 0).label("total_units_sold"),
    )
    query = _apply_filters(query, **filters)
    row = query.one()

    avg_order_value = (row.total_revenue / row.total_orders) if row.total_orders else 0

    return {
        "total_revenue": round(row.total_revenue, 2),
        "total_profit": round(row.total_profit, 2),
        "total_orders": row.total_orders,
        "total_units_sold": row.total_units_sold,
        "average_order_value": round(avg_order_value, 2),
    }


def get_trends(db: Session, granularity: str, **filters):
    # 'week' or 'month' bucketing done in SQL with date_trunc (Postgres-specific)
    trunc_unit = "week" if granularity == "week" else "month"

    query = db.query(
        func.to_char(func.date_trunc(trunc_unit, Sale.sale_date), "YYYY-MM-DD").label("period"),
        func.coalesce(func.sum(Sale.revenue), 0).label("revenue"),
        func.coalesce(func.sum(Sale.profit), 0).label("profit"),
    )
    query = _apply_filters(query, **filters)
    query = query.group_by("period").order_by("period")

    return [
        {"period": r.period, "revenue": round(r.revenue, 2), "profit": round(r.profit, 2)}
        for r in query.all()
    ]


def get_top_products(db: Session, limit: int, **filters):
    query = db.query(
        Product.name.label("product_name"),
        func.coalesce(func.sum(Sale.revenue), 0).label("total_revenue"),
        func.coalesce(func.sum(Sale.quantity), 0).label("total_quantity"),
    ).join(Product, Product.id == Sale.product_id)

    query = _apply_filters(query, **filters)
    query = query.group_by(Product.name).order_by(func.sum(Sale.revenue).desc()).limit(limit)

    return [
        {"product_name": r.product_name, "total_revenue": round(r.total_revenue, 2), "total_quantity": r.total_quantity}
        for r in query.all()
    ]


def get_top_regions(db: Session, limit: int, **filters):
    query = db.query(
        Region.name.label("region_name"),
        func.coalesce(func.sum(Sale.revenue), 0).label("total_revenue"),
        func.count(Sale.id).label("total_orders"),
    ).join(Region, Region.id == Sale.region_id)

    query = _apply_filters(query, **filters)
    query = query.group_by(Region.name).order_by(func.sum(Sale.revenue).desc()).limit(limit)

    return [
        {"region_name": r.region_name, "total_revenue": round(r.total_revenue, 2), "total_orders": r.total_orders}
        for r in query.all()
    ]


def get_customer_analytics(db: Session, limit: int, **filters):
    query = db.query(
        Customer.name.label("customer_name"),
        func.coalesce(func.sum(Sale.revenue), 0).label("total_spent"),
        func.count(Sale.id).label("total_orders"),
    ).join(Customer, Customer.id == Sale.customer_id)

    query = _apply_filters(query, **filters)
    query = query.group_by(Customer.name).order_by(func.sum(Sale.revenue).desc()).limit(limit)

    return [
        {"customer_name": r.customer_name, "total_spent": round(r.total_spent, 2), "total_orders": r.total_orders}
        for r in query.all()
    ]


def get_filtered_sales_for_export(db: Session, **filters):
    query = db.query(
        Sale.sale_date, Product.name.label("product_name"), Region.name.label("region_name"),
        Customer.name.label("customer_name"), Sale.quantity, Sale.unit_price,
        Sale.cost_price, Sale.revenue, Sale.profit,
    ).join(Product, Product.id == Sale.product_id) \
     .join(Region, Region.id == Sale.region_id) \
     .outerjoin(Customer, Customer.id == Sale.customer_id)

    query = _apply_filters(query, **filters)
    query = query.order_by(Sale.sale_date)
    return query.all()
