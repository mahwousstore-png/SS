# ══════════════════════════════════════════════════════════════
#  hook.py — ربط Make.com Webhooks + تسجيل تلقائي
# ══════════════════════════════════════════════════════════════
#  كل إرسال يُسجَّل في logger تلقائياً
#  الروابط محفوظة كما هي بدون تغيير
# ══════════════════════════════════════════════════════════════

import requests
import logging
from datetime import datetime
from settings import HOOK_PRICES, HOOK_PRODUCTS, TIMEOUT

_log = logging.getLogger("hook")


class Hook:
    """ربط Make.com — كل إرسال موثّق."""

    def __init__(self, activity_log=None):
        self.log = activity_log

    # ── إرسال تحديثات أسعار ──────────────────────────────────
    def send_prices(self, updates: list) -> dict:
        payload = {
            "action": "update_prices",
            "timestamp": datetime.utcnow().isoformat(),
            "count": len(updates),
            "data": updates,
        }
        result = self._post(HOOK_PRICES, payload)
        if self.log:
            self.log.record(
                self.log.SEND_MAKE,
                f"تحديث أسعار: {len(updates)} منتج → Make.com",
                "نجاح" if result.get("ok") else "فشل",
                {"count": len(updates), "response": result}
            )
        return result

    # ── إرسال منتجات جديدة ───────────────────────────────────
    def send_products(self, products: list) -> dict:
        payload = {
            "action": "new_products",
            "timestamp": datetime.utcnow().isoformat(),
            "count": len(products),
            "data": products,
        }
        result = self._post(HOOK_PRODUCTS, payload)
        if self.log:
            self.log.record(
                self.log.SEND_MAKE,
                f"منتجات جديدة: {len(products)} → Make.com",
                "نجاح" if result.get("ok") else "فشل",
                {"count": len(products), "response": result}
            )
        return result

    # ── إرسال نتائج مقارنة ───────────────────────────────────
    def send_comparison(self, results: list) -> dict:
        payload = {
            "action": "comparison_report",
            "timestamp": datetime.utcnow().isoformat(),
            "total": len(results),
            "data": results,
        }
        result = self._post(HOOK_PRICES, payload)
        if self.log:
            self.log.record(
                self.log.SEND_MAKE,
                f"نتائج مقارنة: {len(results)} منتج → Make.com",
                "نجاح" if result.get("ok") else "فشل",
                {"count": len(results)}
            )
        return result

    # ── إرسال تنبيهات سعرية ──────────────────────────────────
    def send_alerts(self, alerts: list) -> dict:
        payload = {
            "action": "price_alerts",
            "timestamp": datetime.utcnow().isoformat(),
            "count": len(alerts),
            "severity": "high",
            "data": alerts,
        }
        result = self._post(HOOK_PRICES, payload)
        if self.log:
            self.log.record(
                self.log.ALERT,
                f"تنبيهات سعرية: {len(alerts)} → Make.com",
                "نجاح" if result.get("ok") else "فشل",
                {"count": len(alerts)}
            )
        return result

    # ── فحص الاتصال ──────────────────────────────────────────
    def test(self) -> dict:
        status = {}
        for name, url in [("أسعار", HOOK_PRICES),
                          ("منتجات", HOOK_PRODUCTS)]:
            try:
                r = requests.post(url, json={"action": "ping", "test": True},
                                  timeout=10)
                status[name] = {"ok": r.status_code == 200,
                                "code": r.status_code}
            except Exception as e:
                status[name] = {"ok": False, "error": str(e)}

        if self.log:
            all_ok = all(v.get("ok") for v in status.values())
            self.log.record(
                self.log.CONNECT,
                f"فحص Make.com: {'كل الروابط متصلة' if all_ok else 'يوجد مشكلة'}",
                "نجاح" if all_ok else "فشل",
                status
            )
        return status

    # ── إرسال عام ────────────────────────────────────────────
    def _post(self, url, payload) -> dict:
        try:
            r = requests.post(url, json=payload,
                              headers={"Content-Type": "application/json"},
                              timeout=TIMEOUT)
            return {"ok": r.status_code == 200, "code": r.status_code}
        except requests.RequestException as e:
            _log.error("Hook: %s", e)
            return {"ok": False, "error": str(e)}
