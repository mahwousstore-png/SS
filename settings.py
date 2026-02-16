# ══════════════════════════════════════════════════════════════
#  settings.py — الإعدادات المركزية
# ══════════════════════════════════════════════════════════════
#  كل المفاتيح تُقرأ من ملف .env — لا مفاتيح مكشوفة
#  انسخ .env.example إلى .env وعدّل القيم
# ══════════════════════════════════════════════════════════════

import os
from dotenv import load_dotenv

load_dotenv()

# ── Supabase ─────────────────────────────────────────────────
DB_URL = os.getenv("SUPABASE_URL", "")
DB_KEY = os.getenv("SUPABASE_KEY", "")

# ── Make.com Webhooks ────────────────────────────────────────
HOOK_PRICES   = os.getenv("HOOK_PRICES", "")
HOOK_PRODUCTS = os.getenv("HOOK_PRODUCTS", "")

# ── مفاتيح AI ────────────────────────────────────────────────
GEMINI_KEY     = os.getenv("GEMINI_API_KEY", "")
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY", "")
AI_MODEL       = os.getenv("AI_MODEL", "google/gemini-2.0-flash-exp:free")

# ── إعدادات عامة ─────────────────────────────────────────────
APP_NAME  = "نظام العطور الذكي v15"
MATCH_MIN = int(os.getenv("MATCH_MIN", "75"))
TIMEOUT   = int(os.getenv("TIMEOUT", "15"))

# ── أسماء الجداول ─────────────────────────────────────────────
TBL = {
    "products":     "products",
    "purchases":    "purchases",
    "suppliers":    "suppliers",
    "expenses":     "expenses",
    "price_log":    "price_history",
    "comparisons":  "comparisons",
    "activity_log": "activity_log",
}
