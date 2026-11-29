import enum
from datetime import datetime

from sqlalchemy import String, func, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    AGENT = "AGENT"
    USER = "USER"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), default=UserRole.USER)  # ADMIN, AGENT, USER
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    authored_tickets: Mapped[list["Ticket"]] = relationship(foreign_keys="Ticket.author_id", back_populates="author")
    assigned_tickets: Mapped[list["Ticket"]] = relationship(foreign_keys="Ticket.assignee_id",
                                                            back_populates="assignee")
    messages: Mapped[list["Message"]] = relationship(back_populates="author")
    uploaded_attachments: Mapped[list["Attachment"]] = relationship(back_populates="uploader")
    ticket_histories: Mapped[list["TicketHistory"]] = relationship(back_populates="changed_by_user")

    def __repr__(self) -> str:
        return f"<User #{self.id} - {self.email}>"
