from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class QuestionRequest(BaseModel):
    question: str = Field(..., example="How do I reset my password?")

class MatchResponse(BaseModel):
    matched: bool
    answer: str

class QuestionRequest(BaseModel):
    question: str = Field(..., example="How do I reset my password?")

class MatchResponse(BaseModel):
    matched: bool
    answer: str

# --- NEW: FAQ CRUD Schemas ---
class FAQBase(BaseModel):
    question: str = Field(..., example="What are your support hours?")
    answer: str = Field(..., example="We are available 24/7.")

class FAQCreate(FAQBase):
    pass

class FAQResponse(FAQBase):
    id: int

    class Config:
        from_attributes = True  # Allows Pydantic to read SQLAlchemy model objects directly

class FAQQueryResponse(BaseModel):
    id: int
    question: str
    matched: bool
    matched_faq_id: Optional[int] = None
    answer: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True # Crucial for reading SQLAlchemy models