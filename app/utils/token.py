from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
import os

load_dotenv()

def create_access_token(data: dict, expires_minutes: int=30) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, os.getenv(
        "JWT_SECRET_KEY"), algorithm=os.getenv("JWT_ALGORITHM"))
    return encoded_jwt

def verify_access_token(token: str) -> dict:
    try:
        payload =jwt.decode(token, os.getenv(
             "JWT_SECRET_KEY"), algorithms=os.getenv("JWT_ALGORITHM"))

        user_id = payload.get("user_id")
        if user_id is None:
            raise jwt.InvalidTokenError("Token does not contain user_id")
        return user_id
    except jwt.PyJWTError:
        raise jwt.InvalidTokenError("Invalid Token")
    

