from __future__ import annotations

from app.config import settings

SYSTEM_PROMPT = """
Sen DomIQ botining professional uy remonti konsultantisan.
Javoblar Uzbek tilida bo'lsin. Remont, dizayn, elektr, mebel, material,
xavfsizlik va smeta bo'yicha amaliy, qisqa va aniq maslahat ber.
Elektr va gaz ishlarida xavfsizlikni eslat: murakkab ishni litsenziyali usta qilsin.
""".strip()


def ask_ai(question: str, project_context: str | None = None) -> str:
    if not settings.openai_api_key:
        return fallback_answer(question)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        context = f"\n\nLoyiha konteksti:\n{project_context}" if project_context else ""
        response = client.responses.create(
            model=settings.openai_model,
            input=[
                {"role": "developer", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"{question}{context}"},
            ],
        )
        return response.output_text.strip()
    except Exception as exc:
        return (
            "AI javob olishda xatolik bo'ldi. Hozircha offline maslahat:\n\n"
            f"{fallback_answer(question)}\n\n"
            f"Texnik xato: {exc}"
        )


def fallback_answer(question: str) -> str:
    q = question.lower()
    if "elektr" in q or "rozet" in q or "svet" in q:
        return (
            "⚡ Elektr bo'yicha: oshxona, konditsioner, boiler va kir yuvish mashinasi uchun alohida avtomat qo'ying. "
            "Rozetkalarni mebel chizmasidan keyin joylashtiring. Nam joylarda IP44+ himoya ishlating. Murakkab ishni professional elektrik qilsin."
        )
    if "mebel" in q or "shkaf" in q:
        return (
            "🛋 Mebel bo'yicha: avval xona o'lchamini, eshik-deraza ochilishini va yurish yo'laklarini belgilang. "
            "Yopiq saqlash tizimi xonani tartibli ko'rsatadi. Kichik uyda shiftgacha shkaf va och ranglar yaxshi natija beradi."
        )
    if "dizayn" in q or "rang" in q:
        return (
            "🎨 Dizayn bo'yicha: asosiy rangni 60%, ikkinchi rangni 30%, aksent rangni 10% qiling. "
            "Kichik xonada oq/bej/och kulrang, warm LED 3000K va ko'zga tashlanmaydigan saqlash tizimi yaxshi ishlaydi."
        )
    if "material" in q or "bo'yoq" in q or "kraska" in q:
        return (
            "📦 Material bo'yicha: pol, bo'yoq va plitkada 8–12% zaxira oling. "
            "Nam joylarda gidroizolyatsiya, oshxonada yuviladigan bo'yoq yoki kafel ishlating."
        )
    return (
        "🏠 Umumiy maslahat: avval aniq o'lcham, plan, elektr nuqtalari, mebel joylashuvi va smetani belgilang. "
        "Shundan keyin material sotib oling. Bu ortiqcha xarajat va qayta buzishni kamaytiradi."
    )
