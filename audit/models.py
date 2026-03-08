from datetime import datetime
from enum import Enum

from pydantic import BaseModel
from sqlalchemy import ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from tickets.models import TicketType


class Status(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Run(Base):
    __tablename__ = "run"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    start_time: Mapped[datetime] = mapped_column(default=func.now())
    end_time: Mapped[datetime | None] = mapped_column(default=None)
    status: Mapped[str] = mapped_column(String(50), default=Status.PENDING.value)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user_input: Mapped[str | None] = mapped_column(String(5000))

    user: Mapped["User"] = relationship(back_populates="runs")
    tickets: Mapped[list["Ticket"]] = relationship(back_populates="run")

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    def __repr__(self):
        return f"<Run id={self.id} user_id={self.user_id} status={self.status}>"

    def __str__(self):
        return f"<Run id={self.id} user_id={self.user_id} status={self.status}>"


class RunResponse(BaseModel):
    id: int
    start_time: datetime
    end_time: datetime | None
    status: str
    user_id: int
    user_input: str | None
    
    class Config:
        from_attributes = True


class LLMResponse(BaseModel):
    type: TicketType
    severity_level: int
    llm_summary: str
