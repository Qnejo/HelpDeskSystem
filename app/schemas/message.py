from pydantic import Field, BaseModel


class MessageCreate(BaseModel):
    body: str = Field(..., min_length=1)
