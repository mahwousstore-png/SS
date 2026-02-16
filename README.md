# نظام العطور الذكي v15

نظام متكامل لمقارنة أسعار العطور بالذكاء الاصطناعي مع تسجيل تلقائي لكل عملية.

---

## المميزات

- **مقارنة ذكية** — 4 خوارزميات RapidFuzz لمطابقة المنتجات تلقائياً
- **ذكاء اصطناعي** — Gemini + OpenRouter للتحقق والتحليل واقتراح التسعير
- **تسجيل كل نقطة** — كل إجراء يدوي يُوثَّق تلقائياً (محلي + سحابي)
- **ربط Make.com** — إرسال تلقائي للتنبيهات والتحديثات عبر Webhooks
- **إدارة مالية** — مشتريات + موردون + مصروفات
- **كشف الأخطاء** — تكرارات + أسعار شاذة
- **تصدير شامل** — Excel متعدد الأوراق + CSV

---

## هيكل الملفات

```
perfume_github/
├── app.py              ← التطبيق الرئيسي (5 تبويبات)
├── settings.py         ← الإعدادات المركزية
├── logger.py           ← سجل العمليات التلقائي
├── db.py               ← قاعدة بيانات Supabase
├── matcher.py          ← محرك المطابقة الذكي
├── ai.py               ← خدمات الذكاء الاصطناعي
├── hook.py             ← ربط Make.com Webhooks
├── export.py           ← تصدير Excel / CSV
├── style.py            ← أنماط CSS
├── requirements.txt    ← المتطلبات
├── .env.example        ← نموذج متغيرات البيئة
├── .gitignore          ← ملفات مستثناة من Git
└── README.md           ← هذا الملف
```

---

## ربط الخدمات

```
المستخدم يضغط زر
    ↓
matcher → يطابق المنتجات → يسجّل في logger
    ↓
db → يحفظ النتائج في Supabase → يسجّل في logger
    ↓
hook → يرسل تنبيهات إلى Make.com → يسجّل في logger
    ↓
ai → يتحقق بالذكاء الاصطناعي → يسجّل في logger
    ↓
export → يصدّر الملفات → يسجّل في logger
```

---

## التثبيت والتشغيل

```bash
# 1. استنساخ المشروع
git clone https://github.com/username/perfume-smart-system.git
cd perfume-smart-system

# 2. إنشاء بيئة افتراضية (اختياري)
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 3. تثبيت المتطلبات
pip install -r requirements.txt

# 4. إعداد المفاتيح
cp .env.example .env
# عدّل .env بمفاتيحك الخاصة

# 5. تشغيل التطبيق
streamlit run app.py
```

---

## إعداد المفاتيح

انسخ `.env.example` إلى `.env` واملأ القيم:

| المتغير | الوصف |
|---------|-------|
| `SUPABASE_URL` | رابط مشروع Supabase |
| `SUPABASE_KEY` | مفتاح Supabase (anon) |
| `HOOK_PRICES` | رابط Webhook الأسعار في Make.com |
| `HOOK_PRODUCTS` | رابط Webhook المنتجات في Make.com |
| `GEMINI_API_KEY` | مفتاح Google Gemini |
| `OPENROUTER_API_KEY` | مفتاح OpenRouter (اختياري) |

---

## جداول Supabase المطلوبة

أنشئ هذه الجداول في مشروع Supabase:

```sql
-- المنتجات
CREATE TABLE products (
    id BIGSERIAL PRIMARY KEY,
    product_name TEXT NOT NULL,
    price NUMERIC,
    size TEXT,
    brand TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);

-- المشتريات
CREATE TABLE purchases (
    id BIGSERIAL PRIMARY KEY,
    product_name TEXT NOT NULL,
    quantity INTEGER DEFAULT 1,
    cost_price NUMERIC,
    supplier TEXT,
    total NUMERIC,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- الموردون
CREATE TABLE suppliers (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- المصروفات
CREATE TABLE expenses (
    id BIGSERIAL PRIMARY KEY,
    description TEXT NOT NULL,
    amount NUMERIC,
    category TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- سجل الأسعار
CREATE TABLE price_history (
    id BIGSERIAL PRIMARY KEY,
    product_id BIGINT,
    old_price NUMERIC,
    new_price NUMERIC,
    changed_at TIMESTAMPTZ DEFAULT NOW()
);

-- المقارنات
CREATE TABLE comparisons (
    id BIGSERIAL PRIMARY KEY,
    my_product TEXT,
    comp_product TEXT,
    my_price NUMERIC,
    comp_price NUMERIC,
    match_score NUMERIC,
    recommendation TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- سجل العمليات
CREATE TABLE activity_log (
    id BIGSERIAL PRIMARY KEY,
    action_type TEXT,
    details TEXT,
    result TEXT,
    extra_data TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## التقنيات المستخدمة

| التقنية | الاستخدام |
|---------|----------|
| Streamlit | واجهة المستخدم |
| Supabase | قاعدة البيانات |
| RapidFuzz | مطابقة النصوص |
| Gemini AI | تحقق وتحليل ذكي |
| OpenRouter | مزود AI بديل |
| Make.com | أتمتة Webhooks |
| Pandas | معالجة البيانات |
| XlsxWriter | تصدير Excel |

---

## الترخيص

MIT License
