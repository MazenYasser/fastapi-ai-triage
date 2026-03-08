from datetime import datetime

import redis
from sqlalchemy.orm import Session

from audit.models import Run, Status
from database import engine
from iam.models import User
from ingestion.llm_utils import TriageResponse, triage_ticket_gemini
from tickets.models import Ticket


def run_worker(redis_client: redis.Redis):
    while True:
        run_id = redis_client.brpop(["run_queue"])
        if run_id:
            run_id = run_id[1].decode("utf-8")
            with Session(engine) as db:
                run_obj = (
                    db.query(Run).filter(Run.id == run_id).with_for_update().first()
                )
                if not run_obj:
                    print(f"[WARN] Run with ID {run_id} not found")
                    continue
                process_run(run_obj, db)


def process_run(run_obj: Run, db: Session):
    try:
        run_obj.status = Status.RUNNING.value
        db.commit()
        user = db.query(User).filter(User.id == run_obj.user_id).first()
        if not user:
            raise ValueError(f"User with ID {run_obj.user_id} not found")
        result: TriageResponse = triage_ticket_gemini(run_obj.user_input)
        ticket = Ticket(
            llm_summary=result.llm_summary,
            user_id=run_obj.user_id,
            type=result.type,
            run_id=run_obj.id,
            raw_text=run_obj.user_input,
            severity_level=result.severity_level,
        )
        db.add(ticket)
        run_obj.status = Status.COMPLETED.value
        run_obj.end_time = datetime.now()
        db.commit()
    except Exception as e:
        print(f"Error processing run {run_obj.id}: {e}")
        run_obj.status = Status.FAILED.value
        run_obj.end_time = datetime.now()
        db.commit()


if __name__ == "__main__":
    try:
        redis_client = redis.Redis(host="localhost", port=6379, db=0)
        print("Connected to Redis")
        run_worker(redis_client)
    except redis.exceptions.ConnectionError as e:
        print(f"Error connecting to Redis: {e}")
        exit()
    except KeyboardInterrupt:
        print("Worker interrupted")
        exit()
