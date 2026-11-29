from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(Text)

    tickets: Mapped[list["Ticket"]] = relationship(back_populates="category")

    def __repr__(self) -> str:
        return f"<Category #{self.id} - {self.name}>"
