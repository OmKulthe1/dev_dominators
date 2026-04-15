from contextlib import asynccontextmanager
import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

import difflib
# Import your separated modules
from database import engine, Base, get_db
from models import FAQ, FAQQuery
from schemas import QuestionRequest, MatchResponse
from llm_service import get_groq_match
from schemas import QuestionRequest, MatchResponse, FAQCreate, FAQResponse, FAQQueryResponse
from fastapi.middleware.cors import CORSMiddleware


from pydantic import BaseModel
from auth import create_access_token, verify_admin_role

class LoginRequest(BaseModel):
    username: str
    password: str

# Create tables in the DB if they don't exist
Base.metadata.create_all(bind=engine)

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace "*" with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/login", tags=["Authentication"])
def login(request: LoginRequest):
    """
    Dummy login endpoint. 
    Use username: 'admin' and password: 'admin' to get an admin token.
    """
    # In reality, you would hash the password and check the database here.
    if request.username == ADMIN_USERNAME and request.password == ADMIN_PASSWORD:
        # Create a token payload injecting the "admin" role
        token_payload = {"sub": request.username, "role": "admin"}
        token = create_access_token(token_payload)
        return {"access_token": token, "token_type": "bearer"}
    
    raise HTTPException(status_code=401, detail="Incorrect username or password")

@app.post("/faq/match", response_model=MatchResponse, tags=["FAQ Engine"])
async def match_faq(request: QuestionRequest, db: Session = Depends(get_db)):
    """Matches a user question to existing FAQs using a RAG approach."""
    
    # 1. Fetch FAQs from DB
    all_faqs = db.query(FAQ).all()
    
    scored_faqs = []
    for faq in all_faqs:
        # difflib gives a ratio from 0.0 to 1.0 based on how similar the strings are
        score = difflib.SequenceMatcher(None, request.question.lower(), faq.question.lower()).ratio()
        scored_faqs.append((score, faq))
    
    # 3. Sort by highest score and grab ONLY the top 3 matches
    scored_faqs.sort(key=lambda x: x[0], reverse=True)
    top_3_faqs = [item[1] for item in scored_faqs[:3]]
    
    # 4. Build the context string ONLY using the top 3 results
    faq_text = "\n".join([f"ID: {f.id} | Q: {f.question}\nA: {f.answer}" for f in top_3_faqs])
    # ----------------------------------
    
    # 5. Call the LLM with the optimized, lightweight prompt
    llm_result = await get_groq_match(request.question, faq_text)
    
    # 3. Handle the logic
    # 3. Handle the logic
    matched = llm_result.get("matched", False)
    final_answer = llm_result.get("answer")
    matched_id = llm_result.get("matched_faq_id") # <-- GRAB THE ID HERE
    
    if not matched:
        final_answer = "Flagged for human review"
        matched_id = None # Ensure it's null if no match
        
    # 4. Store the query in DB
    query_log = FAQQuery(
        question=request.question, 
        matched=matched,
        matched_faq_id=matched_id, # <-- ADD IT TO THE DATABASE ROW
        answer=final_answer
    )
    db.add(query_log)
    db.commit()
    
    # 5. Return response (you can optionally add matched_faq_id to your MatchResponse schema too)
    return {"matched": matched, "answer": final_answer}

@app.get("/faq/history", response_model=list[FAQQueryResponse], tags=["Analytics"])
def get_query_history(db: Session = Depends(get_db), admin: dict = Depends(verify_admin_role)):
    """View all user questions and whether they were matched."""
    return db.query(FAQQuery).order_by(FAQQuery.created_at.desc()).all()


@app.post("/faqs", response_model=FAQResponse, tags=["FAQ Management"])
def create_faq(faq: FAQCreate, db: Session = Depends(get_db), admin: dict = Depends(verify_admin_role)):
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
def delete_faq(faq_id: int, db: Session = Depends(get_db), admin: dict = Depends(verify_admin_role)):
    """Delete an FAQ by its ID."""
    db_faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    
    if not db_faq:
        raise HTTPException(status_code=404, detail=f"FAQ with ID {faq_id} not found")
    
    db.delete(db_faq)
    db.commit()
    return {"status": "success", "message": f"FAQ {faq_id} successfully deleted"}