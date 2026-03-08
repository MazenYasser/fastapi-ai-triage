from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from audit.models import Run, RunResponse
from database import Base, engine, get_db
from iam.models import User
from ingestion.hook import router
from tickets.models import Ticket, TicketResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)


@app.get("/")
async def index():
    return {"Hello": "World"}


@app.get("/tickets/", response_model=list[TicketResponse])
async def get_tickets(db: Session = Depends(get_db)):
    tickets = db.query(Ticket).all()
    return tickets


@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int, db: Session = Depends(get_db), q: str | None = None
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=404, detail=f"Ticket with id {ticket_id} not found"
        )
    return ticket


@app.get("/runs", response_model=list[RunResponse])
async def get_runs(db: Session = Depends(get_db)):
    runs = db.query(Run).all()
    return runs


@app.get("/runs/{run_id}", response_model=RunResponse)
async def get_run(run_id: int, db: Session = Depends(get_db)):
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail=f"Run with id {run_id} not found")
    return run
