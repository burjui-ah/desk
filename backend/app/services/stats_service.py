from datetime import datetime
from typing import Dict, List
from sqlalchemy.orm import Session
from .. import models

KEYWORDS = {
    "Утечка": ["утеч", "фреон", "газ"],
    "Шум/вибрация": ["шум", "вибрац", "гуд"],
    "Не включается": ["не включ", "не запуска", "не горит"],
    "Плата/электроника": ["плата", "электрон", "контрол"],
    "Другое": [],
}

def classify_fault(text: str) -> str:
    low = (text or "").lower()
    for name, kws in KEYWORDS.items():
        if name == "Другое":
            continue
        if any(k in low for k in kws):
            return name
    return "Другое"

def stats_summary(db: Session, date_from: datetime, date_to: datetime):
    # Всего заявок за период (по created_at)
    total = (
        db.query(models.Request)
        .filter(models.Request.created_at >= date_from)
        .filter(models.Request.created_at <= date_to)
        .count()
    )

    # Распределение по типам оборудования (по created_at)
    equip_rows = (
        db.query(models.Request.equipment_type)
        .filter(models.Request.created_at >= date_from)
        .filter(models.Request.created_at <= date_to)
        .all()
    )
    equip: Dict[str, int] = {}
    for (t,) in equip_rows:
        key = (t or "").strip() or "(не указано)"
        equip[key] = equip.get(key, 0) + 1

    q = (
        db.query(models.Request)
        .filter(models.Request.status == "done")
        .filter(models.Request.end_repair_at != None)
        .filter(models.Request.end_repair_at >= date_from)
        .filter(models.Request.end_repair_at <= date_to)
    )
    rows = q.all()
    completed = len(rows)

    durations = []
    buckets: Dict[str, int] = {}
    for r in rows:
        if r.start_repair_at and r.end_repair_at:
            delta = r.end_repair_at - r.start_repair_at
            minutes = int(delta.total_seconds() // 60)
            if minutes >= 0:
                durations.append(minutes)

        bucket = classify_fault(r.problem_description)
        buckets[bucket] = buckets.get(bucket, 0) + 1

    avg = int(round(sum(durations) / len(durations))) if durations else 0
    breakdown = [{"name": k, "count": v} for k, v in sorted(buckets.items(), key=lambda x: (-x[1], x[0]))]
    equipment_breakdown = [{"name": k, "count": v} for k, v in sorted(equip.items(), key=lambda x: (-x[1], x[0]))]
    return total, completed, avg, breakdown, equipment_breakdown
