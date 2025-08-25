from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app import schemas, crud, moderation, notifications
from app.database import get_db
import hashlib

router = APIRouter(prefix="/api/v1/moderate", tags=["moderation"])


@router.post("/text", response_model=schemas.ModerationResponse)
async def moderate_text(
    req: schemas.TextModerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    content_hash = hashlib.sha256(req.content.encode()).hexdigest()
    request_obj = crud.create_request(db, req.email, "text", content_hash)
    classification, confidence, reasoning, llm_response = await moderation.moderate_text(req.content)
    crud.save_result(db, request_obj.id, classification, confidence, reasoning, llm_response)

    if classification != "safe":
        alert_message = f"[ALERT] Inappropriate text detected for {req.email}: {classification}"
        
        # Slack
        background_tasks.add_task(notifications.send_slack_notification, alert_message)
        
        # Email
        background_tasks.add_task(
            notifications.send_email_notification,
            req.email,
            "Content Moderation Alert",
            f"Your content was flagged as: {classification}. Reason: {reasoning}"
        )

    return {"classification": classification, "confidence": confidence, "reasoning": reasoning}


@router.post("/image", response_model=schemas.ModerationResponse)
async def moderate_image(
    req: schemas.ImageModerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    content_hash = hashlib.sha256(req.image_url.encode()).hexdigest()
    request_obj = crud.create_request(db, req.email, "image", content_hash)
    classification, confidence, reasoning, llm_response = await moderation.moderate_image(req.image_url)
    crud.save_result(db, request_obj.id, classification, confidence, reasoning, llm_response)

    if classification != "safe":
        alert_message = f"[ALERT] Image flagged for {req.email}: {classification}"
        
        # Slack
        background_tasks.add_task(notifications.send_slack_notification, alert_message)

        # Email
        background_tasks.add_task(
            notifications.send_email_notification,
            req.email,
            "Content Moderation Alert",
            f"Your image was flagged as: {classification}. Reason: {reasoning}"
        )

    return {"classification": classification, "confidence": confidence, "reasoning": reasoning}
