import os
import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"

# This tells FastAPI to look for a Bearer token in the request headers
security = HTTPBearer()

def create_access_token(data: dict):
    """Generates a JWT token valid for 2 hours."""
    to_encode = data.copy()
    # Set expiration time
    expire = datetime.utcnow() + timedelta(hours=2)
    to_encode.update({"exp": expire})
    
    # Encode the payload into a JWT
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Decodes the token and returns the user payload."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token. Access denied.")

def verify_admin_role(user_payload: dict = Depends(get_current_user)):
    """Checks if the decoded token has the 'admin' role."""
    if user_payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Forbidden: Admins only.")
    return user_payload