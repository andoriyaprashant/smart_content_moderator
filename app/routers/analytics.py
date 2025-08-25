from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ModerationRequest, ModerationResult

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])

@router.get("/summary")
def get_summary(user: str, db: Session = Depends(get_db)):
    requests = db.query(ModerationRequest).filter(ModerationRequest.email == user).all()
    total = len(requests)
    flagged = sum(1 for r in requests if r.result and r.result.classification != "safe")

    return {
        "user": user,
        "total_requests": total,
        "flagged_requests": flagged,
        "flagged_percentage": (flagged / total * 100 if total > 0 else 0)
    }
