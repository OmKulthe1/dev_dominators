from pydantic import BaseModel, Field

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