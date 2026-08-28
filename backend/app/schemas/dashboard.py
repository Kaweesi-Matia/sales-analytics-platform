from pydantic import BaseModel
from typing import Optional


class SummaryOut(BaseModel):
    total_revenue: float
    total_profit: float
    total_orders: int
    total_units_sold: int
    average_order_value: float


class TrendPoint(BaseModel):
    period: str
    revenue: float
    profit: float


class TopProductOut(BaseModel):
    product_name: str
    total_revenue: float
    total_quantity: int


class TopRegionOut(BaseModel):
    region_name: str
    total_revenue: float
    total_orders: int


class CustomerAnalyticsOut(BaseModel):
    customer_name: str
    total_spent: float
    total_orders: int


class UploadResultOut(BaseModel):
    rows_received: int
    rows_inserted: int
    rows_skipped: int
    errors: list[str]
