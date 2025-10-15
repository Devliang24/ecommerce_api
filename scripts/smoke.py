#!/usr/bin/env python3
"""
Simple smoke test for the E-commerce API (development mode).

Steps:
1) Health check
2) Admin login and list all orders
3) Demo login
4) Get products and pick first
5) Add to cart (compat route)
6) Checkout (compat route returning full order)
7) Get order detail

Usage:
  BASE_URL=http://localhost:9099 python3 scripts/smoke.py

Exit code is non-zero on failure.
"""
from __future__ import annotations
import json
import os
import sys
import time
from urllib import request, error


BASE_URL = os.environ.get("BASE_URL", "http://localhost:9099").rstrip("/")


def http_json(method: str, path: str, *, headers: dict | None = None, data: dict | None = None):
    url = f"{BASE_URL}{path}"
    body = None
    hdrs = {"Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = request.Request(url, data=body, headers=hdrs, method=method)
    try:
        with request.urlopen(req, timeout=10) as resp:
            raw = resp.read()
            if not raw:
                return None
            return json.loads(raw.decode("utf-8"))
    except error.HTTPError as e:
        try:
            detail = e.read().decode("utf-8")
        except Exception:
            detail = str(e)
        raise RuntimeError(f"HTTP {e.code} {method} {path}: {detail}") from None
    except Exception as e:
        raise RuntimeError(f"Request failed: {method} {path}: {e}") from None


def assert_success(resp: dict, expected_code: int = 200) -> dict:
    if not isinstance(resp, dict) or not resp.get("success") or resp.get("code") != expected_code:
        raise RuntimeError(f"Unexpected success response: {resp}")
    return resp


def health_check():
    print(f"[1/7] Health check: {BASE_URL}/health")
    resp = http_json("GET", "/health")
    assert_success(resp, 200)
    print("  OK")


def login(username: str, password: str) -> str:
    resp = http_json("POST", "/api/v1/auth/login", data={"username": username, "password": password})
    assert_success(resp, 200)
    token = resp.get("data", {}).get("access_token")
    if not token:
        raise RuntimeError("No access_token in response")
    return token


def admin_list_all(token: str):
    print("[2/7] Admin list all orders")
    resp = http_json("GET", "/api/v1/orders/admin/all", headers={"Authorization": f"Bearer {token}"})
    assert_success(resp)
    total = resp.get("data", {}).get("total")
    print(f"  total={total}")


def demo_flow(token: str):
    print("[3/7] Get products and pick one")
    prods = http_json("GET", "/api/v1/products/")
    assert_success(prods)
    items = prods.get("data", {}).get("items", [])
    if not items:
        raise RuntimeError("No products available to pick")
    pid = items[0]["id"]
    print(f"  picked product id={pid}")

    print("[4/7] Add to cart (compat)")
    add = http_json("POST", "/api/v1/cart/add", headers={"Authorization": f"Bearer {token}"}, data={"product_id": pid, "quantity": 1})
    assert_success(add, 201)
    print("  OK")

    print("[5/7] Checkout (compat, returns full order)")
    chk = http_json("POST", "/api/v1/orders/checkout", headers={"Authorization": f"Bearer {token}"}, data={"shipping_address": "Smoke Test Address"})
    assert_success(chk, 201)
    order = chk.get("data")
    if not order or not order.get("id"):
        raise RuntimeError(f"Invalid order payload: {order}")
    oid = order["id"]
    print(f"  order id={oid}, total={order.get('total_price')}")

    print("[6/7] Get order detail")
    od = http_json("GET", f"/api/v1/orders/{oid}", headers={"Authorization": f"Bearer {token}"})
    assert_success(od)
    print("  OK")

    print("[7/7] List my orders")
    lst = http_json("GET", "/api/v1/orders/?sort_by=total_price&sort_order=asc", headers={"Authorization": f"Bearer {token}"})
    assert_success(lst)
    print(f"  count={lst.get('data', {}).get('total')}")


def main():
    try:
        health_check()
        admin_token = login("admin", "admin123")
        print("  Admin login OK")
        admin_list_all(admin_token)
        demo_token = login("demo", "demo123")
        print("  Demo login OK")
        demo_flow(demo_token)
        print("\nSmoke test succeeded.")
    except Exception as e:
        print(f"\nSmoke test failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

