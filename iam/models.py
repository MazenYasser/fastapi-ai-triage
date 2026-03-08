from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(256), unique=True)
    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="user", order_by="Ticket.created_at"
    )
    runs: Mapped[list["Run"]] = relationship(
        back_populates="user", order_by="Run.created_at"
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now())

    def __repr__(self):
        return f"<User id={self.id} name={self.name} email={self.email}>"

    def __str__(self):
        return f"<User id={self.id} name={self.name} email={self.email}>"
