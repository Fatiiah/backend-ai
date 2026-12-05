from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from app.models.user import User
from app.utils.password import verify_password
from app.utils.token import create_access_token
from dotenv import load_dotenv
from app.database import SessionLocal
import os

load_dotenv()

router = APIRouter(prefix='/auth/login', tags=["auth"])

class LoginRequestModel(BaseModel):
    email: str
    password: str

class LoginResponseModel(BaseModel):
    message: str
    user_id: int
    token: str

@router.post("/", response_model=LoginResponseModel)
def login(request: LoginRequestModel):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == request.email
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=401,
                detail="Incorrect password."
            )

        token = create_access_token(
            data={
                "user_id": user.id,
            }
        )

        return LoginResponseModel(
            message="Login successful.",
            user_id=user.id,
            token=token
        )
    finally:
        db.close()