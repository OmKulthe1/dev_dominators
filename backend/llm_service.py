import os
import json
from fastapi import HTTPException
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("Missing GROQ_API_KEY in .env file")

groq_client = AsyncGroq(api_key=GROQ_API_KEY)

async def get_groq_match(user_question: str, faq_context: str) -> dict:
    """Calls Groq API to match the user's question against known FAQs."""
    prompt = f"""
    You are an intelligent support assistant. 
    Given the following FAQs:
    {faq_context}

    Match this user question: "{user_question}"
    
    If the question is closely answered by one of the FAQs, set "matched" to true, provide the "answer", and provide the "matched_faq_id" (integer).
    If the question is NOT answered by the FAQs, set "matched" to false, set "answer" to null, and set "matched_faq_id" to null.
    
    Reply STRICTLY in valid JSON format:
    {{"matched": true/false, "answer": "..." or null, "matched_faq_id": 123 or null}}
    """
    
    try:
        response = await groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            # UPDATE THE LINE BELOW THIS ONE:
            model="llama-3.1-8b-instant", 
            response_format={"type": "json_object"}, 
            temperature=0.0 
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM Error: {str(e)}")