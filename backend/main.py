from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

# Import your separated modules
from database import engine, Base, get_db
from models import FAQ, FAQQuery
from schemas import QuestionRequest, MatchResponse
from llm_service import get_groq_match
from schemas import QuestionRequest, MatchResponse, FAQCreate, FAQResponse # <-- Added new schemas

# Create tables in the DB if they don't exist
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Seed the database with sample FAQs on startup if it's empty."""
    db = next(get_db())
    if db.query(FAQ).count() == 0:
        seed_faqs = [
            {"question": "How do I reset my password?", "answer": "Go to login page and click Forgot Password."},
            {"question": "How do I cancel my subscription?", "answer": "Go to Settings > Billing > Cancel Plan."}
        ]
        for f in seed_faqs:
            db.add(FAQ(question=f["question"], answer=f["answer"]))
        db.commit()
    db.close()
    yield

app = FastAPI(title="Hapticware FAQ Matcher API", lifespan=lifespan)

@app.post("/faq/match", response_model=MatchResponse, tags=["FAQ Engine"])
async def match_faq(request: QuestionRequest, db: Session = Depends(get_db)):
    """Matches a user question to existing FAQs using Groq."""
    
    # 1. Fetch FAQs from DB
    faqs = db.query(FAQ).all()
    faq_text = "\n".join([f"Q: {f.question}\nA: {f.answer}" for f in faqs])
    
    # 2. Call the isolated LLM service
    llm_result = await get_groq_match(request.question, faq_text)
    
    # 3. Handle the logic
    matched = llm_result.get("matched", False)
    final_answer = llm_result.get("answer")
    
    if not matched:
        final_answer = "Flagged for human review"
        
    # 4. Store the query in DB
    query_log = FAQQuery(
        question=request.question, 
        matched=matched, 
        answer=final_answer
    )
    db.add(query_log)
    db.commit()
    
    return {"matched": matched, "answer": final_answer}

@app.get("/faq/history", tags=["Analytics"])
def get_query_history(db: Session = Depends(get_db)):
    """View all user questions and whether they were matched."""
    return db.query(FAQQuery).order_by(FAQQuery.created_at.desc()).all()


@app.post("/faqs", response_model=FAQResponse, tags=["FAQ Management"])
def create_faq(faq: FAQCreate, db: Session = Depends(get_db)):
    """Add a new FAQ to the knowledge base."""
    db_faq = FAQ(question=faq.question, answer=faq.answer)
    db.add(db_faq)
    db.commit()
    db.refresh(db_faq) # Gets the auto-generated ID back from the database
    return db_faq

@app.get("/faqs", response_model=list[FAQResponse], tags=["FAQ Management"])
def get_all_faqs(db: Session = Depends(get_db)):
    """Fetch all available FAQs from the database."""
    return db.query(FAQ).all()

@app.delete("/faqs/{faq_id}", tags=["FAQ Management"])
def delete_faq(faq_id: int, db: Session = Depends(get_db)):
    """Delete an FAQ by its ID."""
    db_faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    
    if not db_faq:
        raise HTTPException(status_code=404, detail=f"FAQ with ID {faq_id} not found")
    
    db.delete(db_faq)
    db.commit()
    return {"status": "success", "message": f"FAQ {faq_id} successfully deleted"}