from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from database import Base

class FAQ(Base):
    __tablename__ = "faqs"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, nullable=False)
    answer = Column(String, nullable=False)

class FAQQuery(Base):
    __tablename__ = "faq_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, nullable=False)
    matched = Column(Boolean, default=False)
    answer = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)