from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime
from ..db import get_db
from ..deps import require_roles
from ..schemas import StatsSummary, FaultBucket
from ..services.stats_service import stats_summary

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/summary", response_model=StatsSummary)
def summary(
    date_from: datetime = Query(..., description="Start datetime, e.g. 2025-01-01T00:00:00"),
    date_to: datetime = Query(..., description="End datetime, e.g. 2025-12-31T23:59:59"),
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin","manager","quality_manager","operator")),
):
    total, completed, avg, faults, equipment = stats_summary(db, date_from, date_to)
    return StatsSummary(
        total_count=total,
        completed_count=completed,
        avg_repair_time_minutes=avg,
        faults_breakdown=[FaultBucket(**x) for x in faults],
        equipment_type_breakdown=[FaultBucket(**x) for x in equipment],
    )
