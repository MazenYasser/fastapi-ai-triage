from datetime import datetime
from enum import Enum

from pydantic import BaseModel
from sqlalchemy import ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class TicketType(Enum):
    BUG = "bug"
    FEATURE = "feature"
    CRASH = "crash"
    OTHER = "other"


class SeverityLevel(Enum):
    LOW = 3
    MEDIUM = 2
    HIGH = 1
    CRITICAL = 0


class Ticket(Base):
    __tablename__ = "ticket"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    run_id: Mapped[int] = mapped_column(ForeignKey("run.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    type: Mapped[str] = mapped_column(String(50))
    severity_level: Mapped[int] = mapped_column(
        Integer(), default=SeverityLevel.LOW.value
    )
    llm_summary: Mapped[str] = mapped_column(String(1000))
    raw_text: Mapped[str] = mapped_column()

    user: Mapped["User"] = relationship(back_populates="tickets")
    run: Mapped["Run"] = relationship(back_populates="tickets")

    def __repr__(self):
        return f"<Ticket id={self.id} type={self.type} severity_level={self.severity_level}>"

    def __str__(self):
        return f"<Ticket id={self.id} type={self.type} severity_level={self.severity_level}>"


class TicketResponse(BaseModel):
    id: int
    type: str
    severity_level: int
    llm_summary: str
    raw_text: str
    run_id: int
    user_id: int

    class Config:
        from_attributes = True
