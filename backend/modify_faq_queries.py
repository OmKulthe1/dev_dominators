from database import engine
from sqlalchemy import text

def add_missing_column():
    try:
        with engine.connect() as conn:
            # This is the raw SQL command to add the column and link it as a Foreign Key
            conn.execute(text("ALTER TABLE faq_queries ADD COLUMN matched_faq_id INTEGER REFERENCES faqs(id);"))
            conn.commit()
            print("✅ Successfully added 'matched_faq_id' to the faq_queries table!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    add_missing_column()