# ══════════════════════════════════════════════════════════════
#  ai.py — خدمات الذكاء الاصطناعي (Gemini + OpenRouter)
# ══════════════════════════════════════════════════════════════
#  مربوط بـ: logger (تسجيل كل استدعاء AI)
# ══════════════════════════════════════════════════════════════

import re
import json
import requests
import logging
from settings import GEMINI_KEY, OPENROUTER_KEY, AI_MODEL, TIMEOUT

_log = logging.getLogger("ai")


class AI:
    """خدمة AI موحدة — كل استدعاء يُسجَّل تلقائياً."""

    def __init__(self, activity_log=None):
        self.log = activity_log

    # ══════════════════════════════════════════════════════════
    #  تحقق تطابق منتجين
    # ══════════════════════════════════════════════════════════
    def verify(self, prod1, price1, prod2, price2) -> dict:
        prompt = (
            f"أنت خبير عطور محترف. قارن بدقة:\n"
            f"المنتج 1: {prod1} — السعر: {price1}\n"
            f"المنتج 2: {prod2} — السعر: {price2}\n\n"
            f"هل هما نفس العطر (نفس البراند والتركيز والحجم)؟\n"
            f'أجب JSON فقط: {{"match": true/false, '
            f'"reason": "...", "confidence": 0.0-1.0}}'
        )
        result = self._call(prompt)
        if self.log:
            self.log.record(
                self.log.AI_VERIFY,
                f"تحقق: {prod1} ↔ {prod2}",
                "نجاح" if result else "فشل",
                {"product1": prod1, "product2": prod2, "result": result}
            )
        return result

    # ══════════════════════════════════════════════════════════
    #  تحليل منتج
    # ══════════════════════════════════════════════════════════
    def analyze(self, product_name) -> dict:
        prompt = (
            f"حلّل هذا العطر كخبير: {product_name}\n"
            f'أجب JSON: {{"brand": "...", "line": "...", '
            f'"concentration": "EDP/EDT/...", "size": "...ml", '
            f'"gender": "رجالي/نسائي/مشترك", '
            f'"price_range": "..."}}'
        )
        result = self._call(prompt)
        if self.log:
            self.log.record(
                self.log.AI_ANALYZE,
                f"تحليل: {product_name}",
                "نجاح" if result else "فشل",
                {"product": product_name, "result": result}
            )
        return result

    # ══════════════════════════════════════════════════════════
    #  اقتراح تسعير
    # ══════════════════════════════════════════════════════════
    def suggest_price(self, name, my_price, comp_price) -> dict:
        prompt = (
            f"أنت مستشار تسعير عطور. المنتج: {name}\n"
            f"سعري: {my_price} ريال | المنافس: {comp_price} ريال\n\n"
            f'اقترح سعراً مثالياً JSON: {{"suggested_price": 0, '
            f'"strategy": "...", "reason": "..."}}'
        )
        result = self._call(prompt)
        if self.log:
            self.log.record(
                self.log.AI_PRICE,
                f"اقتراح سعر: {name} ({my_price} vs {comp_price})",
                "نجاح" if result else "فشل",
                {"product": name, "my": my_price,
                 "comp": comp_price, "result": result}
            )
        return result

    # ══════════════════════════════════════════════════════════
    #  محادثة خبير العطور
    # ══════════════════════════════════════════════════════════
    def chat(self, message, context="") -> str:
        system = ("أنت خبير عطور محترف ومستشار تسعير. "
                  "أجب بالعربية بشكل مختصر ومفيد.")
        if context:
            system += f"\n\nسياق:\n{context}"
        prompt = f"{system}\n\nسؤال: {message}"
        result = self._call(prompt, as_json=False)
        text = result if isinstance(result, str) else str(result)
        if self.log:
            self.log.record(
                self.log.AI_CHAT,
                f"محادثة: {message[:60]}...",
                "نجاح",
                {"question": message, "answer_length": len(text)}
            )
        return text

    # ══════════════════════════════════════════════════════════
    #  استدعاء AI الموحد
    # ══════════════════════════════════════════════════════════
    def _call(self, prompt, as_json=True):
        # محاولة OpenRouter أولاً
        if OPENROUTER_KEY:
            text = self._openrouter(prompt)
            if text:
                return self._parse(text, as_json)
        # ثم Gemini
        if GEMINI_KEY:
            text = self._gemini(prompt)
            if text:
                return self._parse(text, as_json)

        err = {"error": "لا يوجد مفتاح AI متاح"}
        if self.log:
            self.log.record(self.log.ERROR, "فشل استدعاء AI — لا مفتاح", "فشل")
        return err

    def _openrouter(self, prompt):
        try:
            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {OPENROUTER_KEY}"},
                json={"model": AI_MODEL,
                      "messages": [{"role": "user", "content": prompt}]},
                timeout=TIMEOUT
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            _log.warning("OpenRouter: %s", e)
            return None

    def _gemini(self, prompt):
        try:
            url = (f"https://generativelanguage.googleapis.com"
                   f"/v1beta/models/gemini-2.0-flash:generateContent"
                   f"?key={GEMINI_KEY}")
            r = requests.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=TIMEOUT
            )
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            _log.warning("Gemini: %s", e)
            return None

    @staticmethod
    def _parse(text, as_json):
        if not as_json:
            return text
        try:
            m = re.search(r"\{.*\}", text, re.DOTALL)
            if m:
                return json.loads(m.group())
            return {"raw": text}
        except json.JSONDecodeError:
            return {"raw": text}
