# ══════════════════════════════════════════════════════════════
#  logger.py — سجل ذكي يوثّق كل نقطة وكل إجراء تلقائياً
# ══════════════════════════════════════════════════════════════
#  كل عملية في التطبيق تمر من هنا وتُسجَّل:
#    - مَن فعلها (المستخدم)
#    - ماذا فعل (نوع الإجراء)
#    - متى (الوقت)
#    - التفاصيل الكاملة
#    - النتيجة (نجاح / فشل)
#  يحفظ محلياً + يرسل لـ Supabase تلقائياً
# ══════════════════════════════════════════════════════════════

import json
import os
import requests
import logging
from datetime import datetime
from settings import DB_URL, DB_KEY, TBL, TIMEOUT

logging.basicConfig(level=logging.INFO)
_log = logging.getLogger("activity")

LOG_FILE = "activity_log.json"


class ActivityLog:
    """يسجّل كل إجراء يدوي ويوثّقه محلياً + سحابياً."""

    # أنواع الإجراءات المعروفة
    UPLOAD      = "رفع_ملف"
    MATCH       = "مطابقة"
    AI_VERIFY   = "تحقق_AI"
    AI_CHAT     = "محادثة_AI"
    AI_PRICE    = "اقتراح_سعر"
    AI_ANALYZE  = "تحليل_منتج"
    PURCHASE    = "شراء"
    EXPENSE     = "مصروف"
    SUPPLIER    = "مورد"
    EXPORT      = "تصدير"
    SEND_MAKE   = "إرسال_Make"
    DUP_CHECK   = "فحص_تكرار"
    ANOMALY     = "فحص_شذوذ"
    ALERT       = "تنبيه_سعري"
    CONNECT     = "فحص_اتصال"
    ERROR       = "خطأ"

    def __init__(self):
        self.headers = {
            "apikey": DB_KEY,
            "Authorization": f"Bearer {DB_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }
        # تحميل السجل المحلي
        self.local: list[dict] = []
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    self.local = json.load(f)
            except Exception:
                self.local = []

    # ── تسجيل إجراء ──────────────────────────────────────────
    def record(self, action_type: str, details: str,
               result: str = "نجاح", data: dict = None) -> dict:
        """
        سجّل إجراء جديد.
        action_type: نوع الإجراء (استخدم الثوابت أعلاه)
        details:     وصف مختصر لما حدث
        result:      "نجاح" أو "فشل"
        data:        بيانات إضافية (اختياري)
        """
        entry = {
            "time":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action":  action_type,
            "details": details,
            "result":  result,
            "data":    data or {},
        }

        # 1) حفظ محلي
        self.local.append(entry)
        self._save_local()
        _log.info("📝 [%s] %s → %s", action_type, details, result)

        # 2) حفظ سحابي (Supabase)
        self._save_cloud(entry)

        return entry

    # ── جلب السجل ────────────────────────────────────────────
    def get_all(self) -> list[dict]:
        """إرجاع كل السجلات المحلية."""
        return list(reversed(self.local))  # الأحدث أولاً

    def get_by_type(self, action_type: str) -> list[dict]:
        """فلترة السجلات حسب نوع الإجراء."""
        return [e for e in reversed(self.local)
                if e["action"] == action_type]

    def get_today(self) -> list[dict]:
        """سجلات اليوم فقط."""
        today = datetime.now().strftime("%Y-%m-%d")
        return [e for e in reversed(self.local)
                if e["time"].startswith(today)]

    def get_errors(self) -> list[dict]:
        """كل العمليات التي فشلت."""
        return [e for e in reversed(self.local)
                if e["result"] == "فشل"]

    # ── إحصائيات ─────────────────────────────────────────────
    def stats(self) -> dict:
        """إحصائيات سريعة عن العمليات."""
        total = len(self.local)
        success = sum(1 for e in self.local if e["result"] == "نجاح")
        fail = total - success
        today = len(self.get_today())

        types_count = {}
        for e in self.local:
            t = e["action"]
            types_count[t] = types_count.get(t, 0) + 1

        return {
            "إجمالي_العمليات": total,
            "ناجحة": success,
            "فاشلة": fail,
            "عمليات_اليوم": today,
            "حسب_النوع": types_count,
        }

    # ── مسح السجل ────────────────────────────────────────────
    def clear(self):
        """مسح السجل المحلي."""
        self.local = []
        self._save_local()

    # ── داخلي: حفظ محلي ──────────────────────────────────────
    def _save_local(self):
        try:
            with open(LOG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.local, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            _log.error("فشل الحفظ المحلي: %s", exc)

    # ── داخلي: حفظ سحابي ─────────────────────────────────────
    def _save_cloud(self, entry: dict):
        try:
            url = f"{DB_URL}/rest/v1/{TBL['activity_log']}"
            cloud_entry = {
                "action_type": entry["action"],
                "details":     entry["details"],
                "result":      entry["result"],
                "extra_data":  json.dumps(entry["data"], ensure_ascii=False),
                "created_at":  entry["time"],
            }
            requests.post(url, headers=self.headers,
                          json=cloud_entry, timeout=TIMEOUT)
        except Exception as exc:
            _log.warning("فشل الحفظ السحابي: %s", exc)
