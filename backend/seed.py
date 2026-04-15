from database import SessionLocal
from models import FAQ

# Your cleaned-up list of FAQs
faq_data = [
    {"question": "How do I reset my password?", "answer": "Go to the login page and click on 'Forgot Password' to reset it."},
    {"question": "How can I send money to another user?", "answer": "Go to the 'Send Money' section, enter the recipient details, amount, and confirm the payment."},
    {"question": "What should I do if a transaction fails?", "answer": "If a transaction fails, the amount will be refunded automatically within 3-5 business days."},
    {"question": "How can I check my transaction history?", "answer": "Navigate to the 'Transactions' section to view all your past payments and activity."},
    {"question": "Is my payment information secure?", "answer": "Yes, we use encryption and secure protocols to protect your payment information."},
    {"question": "Can I cancel a payment after sending it?", "answer": "Once a payment is processed, it cannot be canceled. Please verify details before sending."},
    {"question": "How do I update my mobile number?", "answer": "Go to your profile settings and update your mobile number after verification."},
    {"question": "What should I do if I sent money to the wrong person?", "answer": "Please contact customer support immediately. Recovery depends on the recipient’s approval."},
    {"question": "How do I enable two-factor authentication?", "answer": "Go to 'Security Settings' and enable two-factor authentication for added security."},
    {"question": "Why is my account temporarily blocked?", "answer": "Your account may be temporarily blocked due to suspicious activity or multiple failed login attempts. Please contact customer support for assistance."},
    {"question": "How long does a refund take?", "answer": "Refunds are usually processed within 3-5 business days."},
    {"question": "How do I contact customer support?", "answer": "You can contact support via the 'Help' section in the app or email us at support@paymentapp.com."}
]

def seed_database():
    db = SessionLocal()
    try:
        # 1. Check if the FAQs are already in there to avoid duplicates
        existing_count = db.query(FAQ).count()
        if existing_count > 2: # Assuming you have the 2 initial ones we added earlier
            print(f"Database already has {existing_count} FAQs. Skipping seed to prevent duplicates.")
            return

        print("Seeding database with new FAQs...")
        
        # 2. Add all FAQs to the database session
        for item in faq_data:
            new_faq = FAQ(question=item["question"], answer=item["answer"])
            db.add(new_faq)
        
        # 3. Commit the transaction to save them to DigitalOcean
        db.commit()
        print(f"Successfully added {len(faq_data)} FAQs to the database!")
        
    except Exception as e:
        print(f"An error occurred: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()