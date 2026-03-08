from sqlalchemy.orm import Session

from audit.models import Run
from database import engine
from iam.models import User
from tickets.models import Ticket

if __name__ == "__main__":
    with Session(engine) as session:
        new_user = User(name="John Doe", email="johndoe@example.com")
        session.add(new_user)
        session.commit()

        new_run = Run(
            user_id=1,
            user_input="The data format appears to be incorrect.",
            status="completed",
        )
        session.add(new_run)
        session.commit()

        new_ticket = Ticket(
            type="bug",
            severity_level=1,
            llm_summary="Data format bug",
            raw_text="A bug has happened that caused incorrect data format displayed",
            run_id=1,
            user_id=1,
        )
        session.add(new_ticket)
        session.commit()
