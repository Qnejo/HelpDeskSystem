from pydantic import BaseModel, Field

from app.models.ticket import TicketStatus, TicketPriority


class TicketCreate(BaseModel):
    subject: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=1)
    priority: TicketPriority = TicketPriority.MEDIUM
    category_id: int | None = None


class TicketUpdate(BaseModel):
    subject: str | None = Field(None, min_length=3, max_length=255)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee_id: int | None = None
    category_id: int | None = None
