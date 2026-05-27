from __future__ import annotations
import json
from openai import OpenAI
from flask import current_app

SYSTEM_PROMPT = """You are a chore management assistant. Parse the user's free-form text into structured chore entries.

For each chore or task mentioned, extract:
- name: descriptive chore name (title-cased, concise)
- recurrence_days: integer days between recurrences (7=weekly, 14=biweekly, 30=monthly, 90=quarterly, 365=yearly), or null for one-time tasks
- suggested_group: high-level category (e.g. Yard, Kitchen, Bathroom, Car, Garage, General)
- suggested_type: specific type within group (e.g. Mow, Deep Clean, Oil Change, Painting)
- area_suggestion: outdoor/structural area if applicable (e.g. Yard, Garage, Car), or null
- room_suggestion: indoor room if applicable (e.g. Kitchen, Bathroom, Bedroom, Living Room), or null
- reason: one sentence explaining how you interpreted the entry

Respond with ONLY valid JSON in this exact shape, no prose:
{"chores": [{"name": "...", "recurrence_days": 7, "suggested_group": "...", "suggested_type": "...", "area_suggestion": "...", "room_suggestion": null, "reason": "..."}]}"""


def is_ai_configured() -> bool:
    cfg = current_app.config
    return bool(cfg.get("OPENAI_API_BASE") and cfg.get("OPENAI_API_KEY") and cfg.get("OPENAI_MODEL_NAME"))


def parse_chores_from_text(text: str) -> dict:
    cfg = current_app.config
    client = OpenAI(
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
    )

    try:
        response = client.chat.completions.create(
            model=cfg["OPENAI_MODEL_NAME"],
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            temperature=0.2,
        )
    except Exception as e:
        return {"error": f"AI connection failed: {e}", "chores": []}

    raw = response.choices[0].message.content or ""
    start = raw.find("{")
    end = raw.rfind("}") + 1
    if start == -1 or end == 0:
        return {"error": "AI returned no valid JSON.", "chores": []}

    try:
        return json.loads(raw[start:end])
    except json.JSONDecodeError as e:
        return {"error": f"JSON parse failed: {e}", "chores": []}
