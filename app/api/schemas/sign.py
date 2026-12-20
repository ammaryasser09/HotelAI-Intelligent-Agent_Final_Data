from typing import List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


class RecognizeRequest(BaseModel):
    frames: List[List[float]] = Field(min_length=1)
    fps: int = Field(default=30, gt=0)

    @field_validator("frames")
    @classmethod
    def check_frame_size(cls, v):
        if any(len(f) != 201 for f in v):
            raise ValueError("كل فريم لازم يكون 201 رقم")
        return v


class Ticket(BaseModel):
    id: str
    dept: str
    priority: str


class RecognizeResponse(BaseModel):
    status: Literal["answered", "waiting", "error"]
    word: Optional[str] = None
    confidence: Optional[float] = None
    question: str = ""
    reply: str = ""
    gloss: List[str] = Field(default_factory=list)
    ticket: Optional[Ticket] = None
    emergency: bool = False
    message: Optional[str] = None