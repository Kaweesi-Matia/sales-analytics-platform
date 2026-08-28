import csv
import io
from datetime import date
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.sales import Product, Region
from app.schemas.dashboard import (
    SummaryOut, TrendPoint, TopProductOut, TopRegionOut, CustomerAnalyticsOut,
)
from app.services import analytics

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def common_filters(
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    product_id: int | None = Query(None),
    region_id: int | None = Query(None),
):
    return {
        "start_date": start_date,
        "end_date": end_date,
        "product_id": product_id,
        "region_id": region_id,
    }


@router.get("/summary", response_model=SummaryOut)
def summary(filters: dict = Depends(common_filters), db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user)):
    return analytics.get_summary(db, **filters)


@router.get("/trends", response_model=list[TrendPoint])
def trends(granularity: str = Query("month", pattern="^(week|month)$"),
           filters: dict = Depends(common_filters), db: Session = Depends(get_db),
           current_user: User = Depends(get_current_user)):
    return analytics.get_trends(db, granularity, **filters)


@router.get("/top-products", response_model=list[TopProductOut])
def top_products(limit: int = Query(5, ge=1, le=50), filters: dict = Depends(common_filters),
                  db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return analytics.get_top_products(db, limit, **filters)


@router.get("/top-regions", response_model=list[TopRegionOut])
def top_regions(limit: int = Query(5, ge=1, le=50), filters: dict = Depends(common_filters),
                 db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return analytics.get_top_regions(db, limit, **filters)


@router.get("/customers", response_model=list[CustomerAnalyticsOut])
def customers(limit: int = Query(10, ge=1, le=100), filters: dict = Depends(common_filters),
              db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return analytics.get_customer_analytics(db, limit, **filters)


@router.get("/products")
def list_products(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return [{"id": p.id, "name": p.name} for p in db.query(Product).order_by(Product.name).all()]


@router.get("/regions")
def list_regions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return [{"id": r.id, "name": r.name} for r in db.query(Region).order_by(Region.name).all()]


@router.get("/export")
def export_csv(filters: dict = Depends(common_filters), db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    rows = analytics.get_filtered_sales_for_export(db, **filters)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["date", "product", "region", "customer", "quantity", "unit_price", "cost_price", "revenue", "profit"])
    for r in rows:
        writer.writerow([r.sale_date, r.product_name, r.region_name, r.customer_name,
                          r.quantity, r.unit_price, r.cost_price, r.revenue, r.profit])
    buffer.seek(0)

    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sales_report.csv"},
    )
