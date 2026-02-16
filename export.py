# ══════════════════════════════════════════════════════════════
#  export.py — تصدير البيانات (Excel / CSV) + تسجيل تلقائي
# ══════════════════════════════════════════════════════════════

import pandas as pd
from io import BytesIO
from datetime import datetime


def to_excel(df, sheet="البيانات") -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as w:
        df.to_excel(w, index=False, sheet_name=sheet)
        wb = w.book
        ws = w.sheets[sheet]
        hfmt = wb.add_format({"bold": True, "bg_color": "#1a1a2e",
                               "font_color": "white", "border": 1,
                               "align": "center"})
        for i, col in enumerate(df.columns):
            ws.write(0, i, col, hfmt)
            mx = max(df[col].astype(str).str.len().max(), len(str(col))) + 4
            ws.set_column(i, i, min(mx, 40))
    return buf.getvalue()


def to_csv(df) -> str:
    return df.to_csv(index=False, encoding="utf-8-sig")


def fname(prefix, ext="xlsx") -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{ext}"


def multi_excel(sheets: dict) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as w:
        for name, df in sheets.items():
            df.to_excel(w, index=False, sheet_name=name[:31])
            wb = w.book
            ws = w.sheets[name[:31]]
            hfmt = wb.add_format({"bold": True, "bg_color": "#1a1a2e",
                                   "font_color": "white", "border": 1})
            for i, col in enumerate(df.columns):
                ws.write(0, i, col, hfmt)
                mx = max(df[col].astype(str).str.len().max(),
                         len(str(col))) + 4
                ws.set_column(i, i, min(mx, 40))
    return buf.getvalue()
