# ══════════════════════════════════════════════════════════════
#  app.py — التطبيق الرئيسي: كل الخدمات مربوطة ببعض
# ══════════════════════════════════════════════════════════════
#  المستخدم يتحكم يدوياً — النظام يسجّل كل نقطة تلقائياً
#
#  الربط الكامل:
#    logger ← يسجّل كل إجراء
#    db     ← يحفظ في Supabase + يسجّل
#    ai     ← يتحقق ويحلل + يسجّل
#    hook   ← يرسل لـ Make.com + يسجّل
#    matcher← يقارن + يسجّل + يحفظ + يرسل تنبيهات
#    export ← يصدّر + يسجّل
# ══════════════════════════════════════════════════════════════

import streamlit as st
import pandas as pd
from datetime import datetime

from settings import APP_NAME
from style import apply
from logger import ActivityLog
from db import DB
from ai import AI
from hook import Hook
from matcher import full_compare, find_duplicates, find_anomalies
from export import to_excel, to_csv, fname, multi_excel

# ── إعداد الصفحة ────────────────────────────────────────────
st.set_page_config(page_title=APP_NAME, page_icon="💎",
                   layout="wide", initial_sidebar_state="expanded")
apply()

# ══════════════════════════════════════════════════════════════
#  تهيئة الخدمات — كلها مربوطة بالسجل
# ══════════════════════════════════════════════════════════════
log  = ActivityLog()           # السجل أولاً
db   = DB(activity_log=log)    # DB مربوط بالسجل
ai   = AI(activity_log=log)    # AI مربوط بالسجل
hook = Hook(activity_log=log)  # Make.com مربوط بالسجل

# ══════════════════════════════════════════════════════════════
#  الشريط الجانبي — حالة الاتصالات + سجل العمليات
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.title(APP_NAME)
    st.divider()

    # حالة الاتصالات
    st.subheader("حالة الاتصالات")
    c1, c2 = st.columns(2)
    with c1:
        db_ok = db.ping()
        st.markdown(
            f'<div class="{"conn-ok" if db_ok else "conn-fail"}">'
            f'{"✅" if db_ok else "❌"} Supabase</div>',
            unsafe_allow_html=True)
    with c2:
        hook_status = hook.test()
        h_ok = all(v.get("ok") for v in hook_status.values())
        st.markdown(
            f'<div class="{"conn-ok" if h_ok else "conn-fail"}">'
            f'{"✅" if h_ok else "⚠️"} Make.com</div>',
            unsafe_allow_html=True)

    st.divider()

    # إحصائيات السجل
    st.subheader("إحصائيات العمليات")
    stats = log.stats()
    sc1, sc2 = st.columns(2)
    sc1.metric("إجمالي", stats["إجمالي_العمليات"])
    sc2.metric("اليوم", stats["عمليات_اليوم"])
    sc3, sc4 = st.columns(2)
    sc3.metric("ناجحة", stats["ناجحة"])
    sc4.metric("فاشلة", stats["فاشلة"])

    st.divider()
    st.caption(f"آخر تحديث: {datetime.now().strftime('%H:%M:%S')}")

# ══════════════════════════════════════════════════════════════
#  التبويبات الرئيسية (5 تبويبات)
# ══════════════════════════════════════════════════════════════
st.title("نظام العطور الذكي الموحد")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "مقارنة وتحقق",
    "إدارة مالية",
    "ذكاء اصطناعي",
    "أدوات وتصدير",
    "سجل العمليات",
])

# ══════════════════════════════════════════════════════════════
#  1) مقارنة وتحقق
# ══════════════════════════════════════════════════════════════
with tab1:
    st.header("رادار المطابقة والمقارنة")

    u1, u2 = st.columns(2)
    with u1:
        f1 = st.file_uploader("ملف منتجاتك", type=["csv", "xlsx"], key="f1")
    with u2:
        f2 = st.file_uploader("ملف المنافسين", type=["csv", "xlsx"], key="f2")

    if f1 and f2:
        df1 = pd.read_csv(f1) if f1.name.endswith(".csv") else pd.read_excel(f1)
        df2 = pd.read_csv(f2) if f2.name.endswith(".csv") else pd.read_excel(f2)

        # تسجيل رفع الملفات
        log.record(log.UPLOAD,
                   f"رفع ملفين: {f1.name} ({len(df1)} صف) + {f2.name} ({len(df2)} صف)",
                   "نجاح",
                   {"file1": f1.name, "rows1": len(df1),
                    "file2": f2.name, "rows2": len(df2)})

        st.info(f"منتجاتك: **{len(df1)}** صف | المنافسين: **{len(df2)}** صف")

        if st.button("ابدأ المقارنة الشاملة", type="primary"):
            with st.spinner("جاري المطابقة الذكية..."):
                # المطابقة مربوطة بكل الخدمات تلقائياً
                res = full_compare(df1, df2,
                                   activity_log=log,
                                   ai_service=ai,
                                   make_service=hook,
                                   db_service=db)
                st.session_state["results"] = res

    # ── عرض النتائج ──────────────────────────────────────────
    if "results" in st.session_state:
        res = st.session_state["results"]
        if not res.empty:
            st.success(f"تم تحليل **{len(res)}** منتج")

            # مقاييس
            m1, m2, m3, m4 = st.columns(4)
            matched = res[res["تطابق%"] > 0]
            higher = res[res["التوصية"].str.contains("أعلى", na=False)]
            lower = res[res["التوصية"].str.contains("أقل", na=False)]
            m1.metric("الإجمالي", len(res))
            m2.metric("تطابق", len(matched))
            m3.metric("سعرك أعلى", len(higher))
            m4.metric("سعرك أقل", len(lower))

            st.dataframe(res, use_container_width=True, height=400)

            # ── تحقق AI فردي ─────────────────────────────────
            st.subheader("التحقق الذكي الفردي")
            sel = st.selectbox("اختر منتجاً:", res["منتجك"].tolist())
            if st.button("تحقق عبر AI"):
                row = res[res["منتجك"] == sel].iloc[0]
                with st.spinner("جاري التحقق..."):
                    v = ai.verify(row["منتجك"], row["سعرك"],
                                  row["المنافس"], row["سعر_المنافس"])
                if isinstance(v, dict) and v.get("match"):
                    st.success(f"تطابق مؤكد: {v.get('reason','')}")
                else:
                    reason = v.get("reason", str(v)) if isinstance(v, dict) else str(v)
                    st.warning(f"تنبيه: {reason}")

            st.divider()

            # ── إرسال Make.com ───────────────────────────────
            if st.button("إرسال النتائج إلى Make.com"):
                with st.spinner("جاري الإرسال..."):
                    r = hook.send_comparison(res.to_dict("records"))
                    if r.get("ok"):
                        st.success("تم الإرسال بنجاح")
                    else:
                        st.error(f"فشل: {r.get('error','')}")

            # ── تصدير ────────────────────────────────────────
            st.divider()
            d1, d2 = st.columns(2)
            with d1:
                xl = to_excel(res, "نتائج_المقارنة")
                st.download_button("تحميل Excel", data=xl,
                                   file_name=fname("مقارنة", "xlsx"),
                                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                log.record(log.EXPORT, "تصدير نتائج المقارنة Excel", "نجاح")
            with d2:
                cv = to_csv(res)
                st.download_button("تحميل CSV", data=cv,
                                   file_name=fname("مقارنة", "csv"),
                                   mime="text/csv")

# ══════════════════════════════════════════════════════════════
#  2) إدارة مالية
# ══════════════════════════════════════════════════════════════
with tab2:
    st.header("المركز المالي")

    sub1, sub2, sub3 = st.tabs(["المشتريات", "الموردون", "المصروفات"])

    # ── المشتريات ────────────────────────────────────────────
    with sub1:
        st.subheader("تسجيل فاتورة")
        with st.form("buy", clear_on_submit=True):
            bc1, bc2, bc3 = st.columns(3)
            with bc1: b_name = st.text_input("المنتج")
            with bc2: b_qty  = st.number_input("الكمية", min_value=1, value=1)
            with bc3: b_cost = st.number_input("التكلفة", min_value=0.0, format="%.2f")
            b_sup = st.text_input("المورد (اختياري)")

            if st.form_submit_button("حفظ", type="primary"):
                if b_name and b_cost > 0:
                    data = {"product_name": b_name, "quantity": b_qty,
                            "cost_price": b_cost, "supplier": b_sup,
                            "total": round(b_qty * b_cost, 2)}
                    db.add_purchase(data)
                    # إرسال تلقائي لـ Make.com
                    hook.send_products([data])
                    st.success("تم الحفظ والإرسال")
                else:
                    st.warning("املأ الاسم والسعر")

        purchases = db.get_purchases()
        if purchases:
            st.subheader("سجل المشتريات")
            st.dataframe(pd.DataFrame(purchases), use_container_width=True)

    # ── الموردون ─────────────────────────────────────────────
    with sub2:
        st.subheader("إضافة مورد")
        with st.form("sup", clear_on_submit=True):
            s1, s2 = st.columns(2)
            with s1: s_name  = st.text_input("الاسم")
            with s2: s_phone = st.text_input("الهاتف")
            s_notes = st.text_area("ملاحظات")
            if st.form_submit_button("إضافة"):
                if s_name:
                    db.add_supplier({"name": s_name, "phone": s_phone,
                                     "notes": s_notes})
                    st.success("تم الإضافة")

        suppliers = db.get_suppliers()
        if suppliers:
            st.dataframe(pd.DataFrame(suppliers), use_container_width=True)

    # ── المصروفات ────────────────────────────────────────────
    with sub3:
        st.subheader("تسجيل مصروف")
        with st.form("exp", clear_on_submit=True):
            e1, e2 = st.columns(2)
            with e1: e_desc = st.text_input("الوصف")
            with e2: e_amt  = st.number_input("المبلغ", min_value=0.0, format="%.2f")
            e_cat = st.selectbox("التصنيف",
                                 ["إيجار", "رواتب", "تسويق", "نقل", "صيانة", "أخرى"])
            if st.form_submit_button("حفظ"):
                if e_desc and e_amt > 0:
                    db.add_expense({"description": e_desc, "amount": e_amt,
                                    "category": e_cat})
                    st.success("تم الحفظ")

        expenses = db.get_expenses()
        if expenses:
            df_e = pd.DataFrame(expenses)
            st.dataframe(df_e, use_container_width=True)
            if "amount" in df_e.columns:
                st.metric("إجمالي المصروفات",
                          f"{df_e['amount'].sum():,.2f} ريال")

# ══════════════════════════════════════════════════════════════
#  3) ذكاء اصطناعي
# ══════════════════════════════════════════════════════════════
with tab3:
    st.header("استديو الذكاء الاصطناعي")

    # ── محادثة ───────────────────────────────────────────────
    st.subheader("محادثة خبير العطور")
    msg = st.chat_input("اسأل عن أي منتج أو استراتيجية...")
    if msg:
        with st.chat_message("user"):
            st.write(msg)
        with st.chat_message("assistant"):
            with st.spinner("جاري التحليل..."):
                reply = ai.chat(msg)
                st.write(reply)

    st.divider()

    # ── تحليل منتج ──────────────────────────────────────────
    st.subheader("تحليل منتج")
    p_name = st.text_input("اسم العطر:")
    if p_name and st.button("حلّل"):
        with st.spinner("جاري التحليل..."):
            a = ai.analyze(p_name)
            if isinstance(a, dict) and "error" not in a:
                for k, v in a.items():
                    st.write(f"**{k}:** {v}")
            else:
                st.write(a)

    st.divider()

    # ── اقتراح تسعير ────────────────────────────────────────
    st.subheader("اقتراح تسعير ذكي")
    tc1, tc2, tc3 = st.columns(3)
    with tc1: sp_n = st.text_input("المنتج", key="sp_n")
    with tc2: sp_m = st.number_input("سعرك", min_value=0.0, key="sp_m")
    with tc3: sp_c = st.number_input("سعر المنافس", min_value=0.0, key="sp_c")
    if sp_n and st.button("اقترح سعراً"):
        with st.spinner("جاري الحساب..."):
            s = ai.suggest_price(sp_n, sp_m, sp_c)
            if isinstance(s, dict):
                if "suggested_price" in s:
                    st.metric("السعر المقترح", f"{s['suggested_price']} ريال")
                if "strategy" in s:
                    st.info(f"الاستراتيجية: {s['strategy']}")
                if "reason" in s:
                    st.write(f"السبب: {s['reason']}")
            else:
                st.write(s)

    st.divider()

    # ── كشف أخطاء ───────────────────────────────────────────
    st.subheader("فحص الأخطاء الذكي")
    ef = st.file_uploader("ارفع ملف للفحص", type=["csv", "xlsx"], key="ef")
    if ef:
        df_c = pd.read_csv(ef) if ef.name.endswith(".csv") else pd.read_excel(ef)
        log.record(log.UPLOAD, f"رفع ملف للفحص: {ef.name} ({len(df_c)} صف)", "نجاح")

        ec1, ec2 = st.columns(2)
        with ec1:
            if st.button("كشف التكرار"):
                with st.spinner("جاري الفحص..."):
                    dups = find_duplicates(df_c, activity_log=log)
                    if not dups.empty:
                        st.warning(f"وُجد **{len(dups)}** تكرار")
                        st.dataframe(dups, use_container_width=True)
                    else:
                        st.success("لا تكرارات")
        with ec2:
            if st.button("كشف أسعار شاذة"):
                with st.spinner("جاري الفحص..."):
                    anom = find_anomalies(df_c, activity_log=log)
                    if not anom.empty:
                        st.warning(f"وُجد **{len(anom)}** سعر شاذ")
                        st.dataframe(anom, use_container_width=True)
                    else:
                        st.success("كل الأسعار طبيعية")

# ══════════════════════════════════════════════════════════════
#  4) أدوات وتصدير
# ══════════════════════════════════════════════════════════════
with tab4:
    st.header("أدوات وتصدير")

    # تصدير شامل
    st.subheader("تصدير شامل من قاعدة البيانات")
    if st.button("تصدير كل البيانات (Excel)"):
        with st.spinner("جاري التجميع..."):
            sheets = {}
            p = db.get_products()
            if p: sheets["المنتجات"] = pd.DataFrame(p)
            pu = db.get_purchases()
            if pu: sheets["المشتريات"] = pd.DataFrame(pu)
            su = db.get_suppliers()
            if su: sheets["الموردون"] = pd.DataFrame(su)
            ex = db.get_expenses()
            if ex: sheets["المصروفات"] = pd.DataFrame(ex)
            co = db.get_comparisons()
            if co: sheets["المقارنات"] = pd.DataFrame(co)

            if sheets:
                data = multi_excel(sheets)
                st.download_button("تحميل الملف الشامل", data=data,
                                   file_name=fname("تصدير_شامل", "xlsx"),
                                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                log.record(log.EXPORT,
                           f"تصدير شامل: {len(sheets)} ورقة",
                           "نجاح",
                           {"sheets": list(sheets.keys())})
            else:
                st.info("لا توجد بيانات")

    st.divider()

    # إرسال يدوي
    st.subheader("إرسال يدوي إلى Make.com")
    hc1, hc2 = st.columns(2)
    with hc1:
        if st.button("إرسال تحديث أسعار"):
            prods = db.get_products()
            if prods:
                r = hook.send_prices(prods)
                st.success("تم") if r.get("ok") else st.error(f"فشل: {r}")
            else:
                st.info("لا منتجات")
    with hc2:
        if st.button("فحص اتصال Make.com"):
            s = hook.test()
            for n, i in s.items():
                st.success(f"{n}: متصل") if i.get("ok") else st.error(f"{n}: غير متصل")

    st.divider()

    # تصدير السجل
    st.subheader("تصدير سجل العمليات")
    if st.button("تصدير السجل (Excel)"):
        entries = log.get_all()
        if entries:
            df_log = pd.DataFrame(entries)
            xl = to_excel(df_log, "سجل_العمليات")
            st.download_button("تحميل السجل", data=xl,
                               file_name=fname("سجل_العمليات", "xlsx"),
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            log.record(log.EXPORT, "تصدير سجل العمليات", "نجاح")
        else:
            st.info("السجل فارغ")

    st.divider()
    st.subheader("معلومات النظام")
    st.json({
        "الإصدار": "15.0",
        "قاعدة_البيانات": "Supabase",
        "AI": "Gemini + OpenRouter",
        "الأتمتة": "Make.com",
        "المطابقة": "RapidFuzz (4 خوارزميات)",
        "التسجيل": "تلقائي لكل عملية",
    })

# ══════════════════════════════════════════════════════════════
#  5) سجل العمليات — يعرض كل شيء حصل
# ══════════════════════════════════════════════════════════════
with tab5:
    st.header("سجل العمليات الكامل")
    st.caption("كل إجراء يدوي يُسجَّل هنا تلقائياً مع الوقت والتفاصيل والنتيجة")

    # فلتر
    filter_type = st.selectbox("فلتر حسب النوع:", ["الكل"] + [
        log.UPLOAD, log.MATCH, log.AI_VERIFY, log.AI_CHAT,
        log.AI_PRICE, log.AI_ANALYZE, log.PURCHASE, log.EXPENSE,
        log.SUPPLIER, log.EXPORT, log.SEND_MAKE, log.DUP_CHECK,
        log.ANOMALY, log.ALERT, log.CONNECT, log.ERROR,
    ])

    if filter_type == "الكل":
        entries = log.get_all()
    else:
        entries = log.get_by_type(filter_type)

    if entries:
        st.info(f"عدد السجلات: **{len(entries)}**")
        for e in entries:
            css = "log-ok" if e["result"] == "نجاح" else "log-fail"
            icon = "✅" if e["result"] == "نجاح" else "❌"
            st.markdown(
                f'<div class="log-entry {css}">'
                f'<b>{icon} [{e["action"]}]</b> — {e["details"]}<br>'
                f'<small>🕐 {e["time"]} | النتيجة: {e["result"]}</small>'
                f'</div>',
                unsafe_allow_html=True
            )
            if e.get("data"):
                with st.expander("تفاصيل إضافية"):
                    st.json(e["data"])
    else:
        st.info("لا توجد سجلات بعد. ابدأ باستخدام التطبيق وسيُسجَّل كل شيء تلقائياً.")

    st.divider()
    if st.button("مسح السجل", type="secondary"):
        log.clear()
        st.success("تم مسح السجل")
        st.rerun()
