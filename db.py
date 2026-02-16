# ══════════════════════════════════════════════════════════════
#  db.py — قاعدة بيانات Supabase + تسجيل تلقائي لكل عملية
# ══════════════════════════════════════════════════════════════

import requests
import logging
from datetime import datetime
from settings import DB_URL, DB_KEY, TBL, TIMEOUT

_log = logging.getLogger("db")


class DB:
    """كل عمليات قاعدة البيانات — مربوطة بالسجل تلقائياً."""

    def __init__(self, activity_log=None):
        self.url = DB_URL
        self.h = {
            "apikey": DB_KEY,
            "Authorization": f"Bearer {DB_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }
        self.log = activity_log  # ربط بسجل العمليات

    # ── طلب عام ──────────────────────────────────────────────
    def _req(self, method, table, data=None, params=None):
        url = f"{self.url}/rest/v1/{table}"
        if params:
            url += "?" + "&".join(f"{k}={v}" for k, v in params.items())
        try:
            r = requests.request(method, url, headers=self.h,
                                 json=data, timeout=TIMEOUT)
            if r.status_code in (200, 201):
                return r.json() if r.text else []
            _log.error("DB %s %s → %s", method, table, r.status_code)
            return None
        except requests.RequestException as e:
            _log.error("DB اتصال: %s", e)
            return None

    # ── فحص الاتصال ──────────────────────────────────────────
    def ping(self) -> bool:
        try:
            r = requests.get(f"{self.url}/rest/v1/",
                             headers=self.h, timeout=5)
            ok = r.status_code == 200
            if self.log:
                self.log.record(self.log.CONNECT,
                                "فحص اتصال Supabase",
                                "نجاح" if ok else "فشل")
            return ok
        except Exception:
            return False

    # ══════════════════════════════════════════════════════════
    #  المنتجات
    # ══════════════════════════════════════════════════════════
    def get_products(self, limit=1000):
        return self._req("GET", TBL["products"],
                         params={"select": "*", "limit": str(limit)})

    def add_product(self, item: dict):
        item["created_at"] = datetime.utcnow().isoformat()
        res = self._req("POST", TBL["products"], data=item)
        if self.log:
            self.log.record(self.log.PURCHASE,
                            f"إضافة منتج: {item.get('product_name','')}",
                            "نجاح" if res else "فشل",
                            item)
        return res

    def update_product(self, pid: int, updates: dict):
        updates["updated_at"] = datetime.utcnow().isoformat()
        return self._req("PATCH", TBL["products"], data=updates,
                         params={"id": f"eq.{pid}"})

    def delete_product(self, pid: int):
        return self._req("DELETE", TBL["products"],
                         params={"id": f"eq.{pid}"})

    # ══════════════════════════════════════════════════════════
    #  المشتريات
    # ══════════════════════════════════════════════════════════
    def get_purchases(self):
        return self._req("GET", TBL["purchases"],
                         params={"select": "*", "order": "created_at.desc"})

    def add_purchase(self, item: dict):
        item["created_at"] = datetime.utcnow().isoformat()
        res = self._req("POST", TBL["purchases"], data=item)
        if self.log:
            self.log.record(self.log.PURCHASE,
                            f"فاتورة: {item.get('product_name','')} × {item.get('quantity',1)}",
                            "نجاح" if res else "فشل",
                            item)
        return res

    # ══════════════════════════════════════════════════════════
    #  الموردون
    # ══════════════════════════════════════════════════════════
    def get_suppliers(self):
        return self._req("GET", TBL["suppliers"],
                         params={"select": "*"})

    def add_supplier(self, item: dict):
        res = self._req("POST", TBL["suppliers"], data=item)
        if self.log:
            self.log.record(self.log.SUPPLIER,
                            f"مورد جديد: {item.get('name','')}",
                            "نجاح" if res else "فشل",
                            item)
        return res

    # ══════════════════════════════════════════════════════════
    #  المصروفات
    # ══════════════════════════════════════════════════════════
    def get_expenses(self):
        return self._req("GET", TBL["expenses"],
                         params={"select": "*", "order": "created_at.desc"})

    def add_expense(self, item: dict):
        item["created_at"] = datetime.utcnow().isoformat()
        res = self._req("POST", TBL["expenses"], data=item)
        if self.log:
            self.log.record(self.log.EXPENSE,
                            f"مصروف: {item.get('description','')} — {item.get('amount',0)}",
                            "نجاح" if res else "فشل",
                            item)
        return res

    # ══════════════════════════════════════════════════════════
    #  سجل الأسعار
    # ══════════════════════════════════════════════════════════
    def log_price(self, record: dict):
        record["changed_at"] = datetime.utcnow().isoformat()
        return self._req("POST", TBL["price_log"], data=record)

    def get_price_history(self, pid: int):
        return self._req("GET", TBL["price_log"],
                         params={"product_id": f"eq.{pid}",
                                 "select": "*",
                                 "order": "changed_at.desc"})

    # ══════════════════════════════════════════════════════════
    #  نتائج المقارنات
    # ══════════════════════════════════════════════════════════
    def save_comparison(self, item: dict):
        item["created_at"] = datetime.utcnow().isoformat()
        return self._req("POST", TBL["comparisons"], data=item)

    def get_comparisons(self):
        return self._req("GET", TBL["comparisons"],
                         params={"select": "*", "order": "created_at.desc"})
