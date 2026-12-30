from fastapi import APIRouter, Depends, HTTPException

from config import verify_api_key
from schemas.reminders import ReminderMessagesRequest, ReminderMessagesResponse
from services.reminder_messages import generate_reminder_messages

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("/messages", response_model=ReminderMessagesResponse)
async def reminder_messages(body: ReminderMessagesRequest, _: str = Depends(verify_api_key)):
    try:
        return generate_reminder_messages(body)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Reminder messages error: {exc}") from exc
