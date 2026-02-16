# ══════════════════════════════════════════════════════════════
#  matcher.py — محرك المطابقة الذكي + كشف الأخطاء
# ══════════════════════════════════════════════════════════════
#  مربوط بـ: logger (تسجيل) + ai (تحقق) + db (حفظ) + make (إرسال)
# ══════════════════════════════════════════════════════════════

import re
import pandas as pd
import numpy as np
from rapidfuzz import fuzz, process
from settings import MATCH_MIN


# ── تنظيف الأسماء ───────────────────────────────────────────
def clean(name: str) -> str:
    if not isinstance(name, str):
        return ""
    name = name.strip().lower()
    name = re.sub(r"\s+", " ", name)
    name = re.sub(r"\d+\s*ml", "", name)
    name = re.sub(r"[^\w\s]", " ", name)
    return name.strip()


def get_size(text: str) -> str:
    if not isinstance(text, str):
        return ""
    m = re.search(r"(\d+)\s*ml", text, re.IGNORECASE)
    return f"{m.group(1)}ml" if m else ""


# ── نسبة التطابق (4 خوارزميات) ───────────────────────────────
def score(n1: str, n2: str) -> float:
    c1, c2 = clean(n1), clean(n2)
    if not c1 or not c2:
        return 0.0
    return round(np.mean([
        fuzz.ratio(c1, c2),
        fuzz.partial_ratio(c1, c2),
        fuzz.token_sort_ratio(c1, c2),
        fuzz.token_set_ratio(c1, c2),
    ]), 2)


# ── أفضل تطابق من قائمة ─────────────────────────────────────
def best_match(name: str, candidates: list, threshold: int = None):
    threshold = threshold or MATCH_MIN
    c = clean(name)
    if not c or not candidates:
        return None, 0
    cleaned = [clean(x) for x in candidates]
    hit = process.extractOne(c, cleaned,
                             scorer=fuzz.token_set_ratio,
                             score_cutoff=threshold)
    if hit:
        idx = cleaned.index(hit[0])
        return candidates[idx], hit[1]
    return None, 0


# ── اكتشاف عمود السعر تلقائياً ──────────────────────────────
def _find_price_col(df):
    keys = ["price", "سعر", "cost", "تكلفة", "sar", "ريال"]
    for col in df.columns:
        if any(k in col.lower() for k in keys):
            return col
    for col in df.columns:
        if pd.to_numeric(df[col], errors="coerce").notna().sum() > len(df) * 0.5:
            return col
    return df.columns[1] if len(df.columns) > 1 else df.columns[0]


def _num(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def _label(pct):
    if pct is None:
        return "⚪ لا مقارنة"
    if pct > 15:
        return "🔴 أعلى بكثير — خفّض"
    if pct > 5:
        return "🟡 أعلى قليلاً — راجع"
    if pct < -15:
        return "🔵 أقل بكثير — ارفع"
    if pct < -5:
        return "🟢 تنافسي — ممتاز"
    return "⚪ متقارب — مستقر"


# ══════════════════════════════════════════════════════════════
#  التحليل الشامل — مربوط بكل الخدمات
# ══════════════════════════════════════════════════════════════
def full_compare(df_my, df_comp, activity_log=None,
                 ai_service=None, make_service=None, db_service=None):
    """
    مقارنة شاملة بين ملفين + تسجيل + تحقق AI + حفظ DB + إرسال Make.
    المستخدم يتحكم يدوياً — النظام يسجّل كل نقطة.
    """
    if df_my.empty or df_comp.empty:
        return pd.DataFrame()

    nc_my = df_my.columns[0]
    pc_my = _find_price_col(df_my)
    nc_co = df_comp.columns[0]
    pc_co = _find_price_col(df_comp)

    comp_names = df_comp[nc_co].dropna().tolist()
    rows = []

    for _, r in df_my.iterrows():
        my_name = str(r.get(nc_my, ""))
        my_price = _num(r.get(pc_my, 0))
        size = get_size(my_name)

        matched, sc = best_match(my_name, comp_names)

        comp_price = 0.0
        if matched:
            cr = df_comp[df_comp[nc_co] == matched].iloc[0]
            comp_price = _num(cr.get(pc_co, 0))

        diff = round(my_price - comp_price, 2) if comp_price else None
        pct = round((diff / comp_price) * 100, 1) if comp_price and diff else None

        rows.append({
            "منتجك": my_name,
            "الحجم": size,
            "سعرك": my_price,
            "المنافس": matched or "—",
            "سعر_المنافس": comp_price or "—",
            "تطابق%": sc,
            "فرق_السعر": diff if diff is not None else "—",
            "فرق%": pct if pct is not None else "—",
            "التوصية": _label(pct),
        })

    result = pd.DataFrame(rows)

    # ── تسجيل تلقائي ─────────────────────────────────────────
    if activity_log:
        matched_count = len([r for r in rows if r["المنافس"] != "—"])
        alerts = len([r for r in rows
                      if isinstance(r["فرق%"], (int, float)) and abs(r["فرق%"]) > 15])
        activity_log.record(
            activity_log.MATCH,
            f"مقارنة {len(rows)} منتج — تطابق {matched_count} — تنبيهات {alerts}",
            "نجاح",
            {"total": len(rows), "matched": matched_count, "alerts": alerts}
        )

    # ── حفظ في DB تلقائياً ────────────────────────────────────
    if db_service:
        try:
            for r in rows:
                if r["المنافس"] != "—":
                    db_service.save_comparison({
                        "my_product": r["منتجك"],
                        "comp_product": r["المنافس"],
                        "my_price": r["سعرك"],
                        "comp_price": r["سعر_المنافس"],
                        "match_score": r["تطابق%"],
                        "recommendation": r["التوصية"],
                    })
        except Exception:
            pass

    # ── إرسال تنبيهات Make.com تلقائياً ──────────────────────
    if make_service:
        try:
            alerts_data = [r for r in rows
                           if isinstance(r["فرق%"], (int, float)) and abs(r["فرق%"]) > 15]
            if alerts_data:
                make_service.send_alerts(alerts_data)
                if activity_log:
                    activity_log.record(
                        activity_log.ALERT,
                        f"إرسال {len(alerts_data)} تنبيه سعري إلى Make.com",
                        "نجاح"
                    )
        except Exception:
            pass

    return result


# ══════════════════════════════════════════════════════════════
#  كشف التكرار
# ══════════════════════════════════════════════════════════════
def find_duplicates(df, name_col=None, threshold=90, activity_log=None):
    name_col = name_col or df.columns[0]
    names = df[name_col].dropna().tolist()
    dups = []
    for i, n1 in enumerate(names):
        for j in range(i + 1, len(names)):
            sc = score(n1, names[j])
            if sc >= threshold:
                dups.append({
                    "المنتج_1": n1,
                    "المنتج_2": names[j],
                    "تشابه%": sc,
                })
    result = pd.DataFrame(dups)
    if activity_log:
        activity_log.record(
            activity_log.DUP_CHECK,
            f"فحص {len(names)} منتج — وُجد {len(dups)} تكرار",
            "نجاح",
            {"checked": len(names), "duplicates": len(dups)}
        )
    return result


# ══════════════════════════════════════════════════════════════
#  كشف أسعار شاذة
# ══════════════════════════════════════════════════════════════
def find_anomalies(df, price_col=None, activity_log=None):
    price_col = price_col or _find_price_col(df)
    prices = pd.to_numeric(df[price_col], errors="coerce")
    q1, q3 = prices.quantile(0.25), prices.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr

    bad = df[(prices < lo) | (prices > hi)].copy()
    bad["نوع"] = np.where(prices[bad.index] < lo, "منخفض_جداً", "مرتفع_جداً")

    if activity_log:
        activity_log.record(
            activity_log.ANOMALY,
            f"فحص أسعار — وُجد {len(bad)} شذوذ من {len(df)}",
            "نجاح",
            {"total": len(df), "anomalies": len(bad)}
        )
    return bad
