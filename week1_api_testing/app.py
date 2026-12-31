from __future__ import annotations

from copy import deepcopy
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="Mini Order Pricing & Coupon Service",
    version="0.1.0",
    description="Week 1 AI Testing Lab target API",
)

INITIAL_COUPONS: dict[str, dict[str, Any]] = {
    "SAVE10": {"code": "SAVE10", "discount_amount": 10.0, "used": False, "expired": False},
    "SAVE30": {"code": "SAVE30", "discount_amount": 30.0, "used": False, "expired": False},
    "USED10": {"code": "USED10", "discount_amount": 10.0, "used": True, "expired": False},
    "EXPIRED10": {"code": "EXPIRED10", "discount_amount": 10.0, "used": False, "expired": True},
}

_coupons: dict[str, dict[str, Any]] = deepcopy(INITIAL_COUPONS)
_orders: list[dict[str, Any]] = []


def reset_state() -> None:
    """Reset in-memory coupons and orders for deterministic test runs."""
    _coupons.clear()
    _coupons.update(deepcopy(INITIAL_COUPONS))
    _orders.clear()


class PriceCalculateRequest(BaseModel):
    amount: float
    is_vip: bool = False
    coupon_code: str | None = None


class OrderCreateRequest(PriceCalculateRequest):
    user_id: str


def _lookup_coupon(code: str | None) -> dict[str, Any] | None:
    if code is None:
        return None
    coupon = _coupons.get(code)
    if coupon is None:
        raise HTTPException(status_code=404, detail=f"Coupon '{code}' not found")
    if coupon["used"]:
        raise HTTPException(status_code=409, detail=f"Coupon '{code}' has already been used")
    return coupon


def _compute_price(amount: float, is_vip: bool, coupon: dict[str, Any] | None) -> dict[str, Any]:
    full_reduction = 20.0 if amount > 100 else 0.0
    after_full = amount - full_reduction

    vip_discount = round(after_full * 0.1, 2) if is_vip else 0.0
    after_vip = after_full - vip_discount

    coupon_discount = coupon["discount_amount"] if coupon else 0.0
    final_amount = round(after_vip - coupon_discount, 2)

    return {
        "original_amount": round(amount, 2),
        "full_reduction": round(full_reduction, 2),
        "vip_discount": round(vip_discount, 2),
        "coupon_discount": round(coupon_discount, 2),
        "final_amount": final_amount,
        "coupon_code": coupon["code"] if coupon else None,
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/coupons/{code}")
def get_coupon(code: str) -> dict[str, Any]:
    coupon = _coupons.get(code)
    if coupon is None:
        raise HTTPException(status_code=404, detail=f"Coupon '{code}' not found")
    return coupon


@app.post("/api/price/calculate")
def calculate_price(payload: PriceCalculateRequest) -> dict[str, Any]:
    coupon = _lookup_coupon(payload.coupon_code)
    return _compute_price(payload.amount, payload.is_vip, coupon)


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderCreateRequest) -> dict[str, Any]:
    coupon = _lookup_coupon(payload.coupon_code)
    pricing = _compute_price(payload.amount, payload.is_vip, coupon)

    if coupon is not None:
        coupon["used"] = True

    order = {
        "order_id": f"ord_{uuid4().hex[:8]}",
        "user_id": payload.user_id,
        **pricing,
    }
    _orders.append(order)
    return order
