import redis
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from audit.models import Run
from database import get_db
from iam.models import User

redis_client = redis.Redis(host='localhost', port=6379, db=0)

router = APIRouter()


class WebhookEvent(BaseModel):
    user_id: int
    raw_text: str


@router.post("/webhook")
async def hook(event: WebhookEvent, db=Depends(get_db)):
    try:
        run = Run(user_id=event.user_id, user_input=event.raw_text)
        db.add(run)
        db.commit()
        db.refresh(run)
        redis_client.lpush("run_queue", run.id)
        return {"message": "Message received", "run_id": run.id}
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Invalid user ID: {e}")
        
