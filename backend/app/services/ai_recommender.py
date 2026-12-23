import json
import os
from typing import List

import httpx

from ..config import settings
from ..models import Tour
from ..schemas import QuizRequest

# Простые правила соответствия "характер/энергия/климат" -> теги
CHARACTER_TAGS = {
    "интроверт": ["релакс", "природа", "йога", "романтика"],
    "экстраверт": ["активный", "ночная жизнь", "город", "экстрим"],
    "амбиверт": ["культура", "гастрономия", "пляж"],
}
ENERGY_TAGS = {
    "спокойный": ["релакс", "пляж", "йога", "романтика"],
    "активный": ["активный", "экстрим", "дайвинг", "природа"],
}
CLIMATE_TAGS = {
    "море": ["пляж", "дайвинг", "романтика"],
    "горы": ["природа", "активный", "экстрим"],
    "город": ["город", "культура", "история", "ночная жизнь"],
    "экзотика": ["экзотика", "природа", "дайвинг"],
}
BUDGET_RANGE = {
    "эконом": (0, 60000),
    "комфорт": (60000, 120000),
    "люкс": (120000, 10_000_000),
}


def _rule_score(tour: Tour, quiz: QuizRequest) -> tuple[float, str]:
    score = 50.0
    reasons = []

    tour_tags = set(tour.tags or [])
    interests = set(quiz.interests or [])

    overlap = tour_tags & interests
    if overlap:
        score += 15 * len(overlap)
        reasons.append(f"совпадает с интересами: {', '.join(sorted(overlap))}")

    for mapping, value in ((CHARACTER_TAGS, quiz.character), (ENERGY_TAGS, quiz.energy), (CLIMATE_TAGS, quiz.climate)):
        if value and value.lower() in mapping:
            matched = tour_tags & set(mapping[value.lower()])
            if matched:
                score += 8
                reasons.append(f"{value.lower()}: {', '.join(sorted(matched))}")

    if quiz.budget and quiz.budget.lower() in BUDGET_RANGE:
        lo, hi = BUDGET_RANGE[quiz.budget.lower()]
        if lo <= tour.price <= hi:
            score += 10
            reasons.append(f"бюджет «{quiz.budget.lower()}»")

    if quiz.duration_days:
        diff = abs(tour.duration_days - quiz.duration_days)
        if diff <= 1:
            score += 10
            reasons.append(f"длительность {tour.duration_days} дн.")
        elif diff <= 3:
            score += 5

    if quiz.people_count and tour.people_count >= quiz.people_count:
        score += 5

    if quiz.free_text:
        text = quiz.free_text.lower()
        for tag in tour_tags:
            if tag in text:
                score += 3
                reasons.append(f"упомянуто «{tag}»")

    score = min(score, 100.0)
    if not reasons:
        reasons.append("подходит по базовым параметрам")
    return score, "; ".join(reasons[:4])


async def recommend(tours: List[Tour], quiz: QuizRequest) -> dict:
    # 1. Попробовать LLM, если есть ключ
    if settings.LLM_API_KEY:
        try:
            return await _llm_recommend(tours, quiz)
        except Exception as e:
            # fallback ниже
            pass

    # 2. Rule-based fallback
    scored = []
    for t in tours:
        s, reason = _rule_score(t, quiz)
        scored.append((s, t, reason))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:3]

    recs = [{"tour": t, "score": round(s, 1), "reason": r} for s, t, r in top]
    summary = (
        "Маршрут подобран по анкете без использования LLM. "
        f"Рекомендуемые туры: {', '.join(t.title for _, t, _ in top)}."
    )
    return {"recommendations": recs, "route_summary": summary, "source": "rules"}


SYSTEM_PROMPT = (
    "Ты — эксперт по подбору туристических туров. Отвечай строго валидным JSON "
    "без пояснений и markdown вида: "
    '{"recommended_tour_ids": [..], "reason": "...", "route_summary": "..."}'
)


def _build_llm_prompt(tours: List[Tour], quiz: QuizRequest) -> str:
    catalog = [
        {
            "id": t.id,
            "title": t.title,
            "country": t.country,
            "description": t.description,
            "price": t.price,
            "duration_days": t.duration_days,
            "tags": t.tags or [],
        }
        for t in tours
    ]
    return (
            "Каталог туров (JSON):\n"
            + json.dumps(catalog, ensure_ascii=False)
            + "\n\nАнкета клиента (JSON):\n"
            + json.dumps(quiz.model_dump(exclude_none=True), ensure_ascii=False)
            + "\n\nВыбери ровно до 3 лучших туров из каталога и верни JSON вида "
              '{"recommended_tour_ids": [...], "reason": "краткое объяснение на русском", '
              '"route_summary": "описание маршрута/рекомендации на русском"}.'
    )


async def _llm_recommend(tours: List[Tour], quiz: QuizRequest) -> dict:
    url = settings.LLM_BASE_URL.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_llm_prompt(tours, quiz)},
        ],
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    content = data["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    ids = parsed.get("recommended_tour_ids", [])[:3]

    by_id = {t.id: t for t in tours}
    recs = []
    for i, tid in enumerate(ids):
        if tid in by_id:
            recs.append({
                "tour": by_id[tid],
                "score": round(100 - i * 10, 1),
                "reason": parsed.get("reason", "Рекомендация ИИ"),
            })
    if not recs:
        raise ValueError("LLM вернул пустой список рекомендаций")

    return {
        "recommendations": recs,
        "route_summary": parsed.get("route_summary"),
        "source": "llm",
    }