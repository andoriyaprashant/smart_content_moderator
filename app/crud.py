from sqlalchemy.orm import Session
from app import models

def create_request(db: Session, email: str, content_type: str, content_hash: str):
    req = models.ModerationRequest(email=email, content_type=content_type, content_hash=content_hash)
    db.add(req)
    db.commit()
    db.refresh(req)
    return req

def save_result(db: Session, request_id: int, classification: str, confidence: float, reasoning: str, llm_response: str):
    result = models.ModerationResult(
        request_id=request_id,
        classification=classification,
        confidence=confidence,
        reasoning=reasoning,
        llm_response=llm_response
    )
    db.add(result)
    db.commit()
    return result

def log_notification(db: Session, request_id: int, channel: str, status: str):
    log = models.NotificationLog(request_id=request_id, channel=channel, status=status)
    db.add(log)
    db.commit()
    return log
