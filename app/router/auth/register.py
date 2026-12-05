from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from app.models.user import User
from app.utils.password import hash_password
from app.utils.token import create_access_token
from dotenv import load_dotenv
from app.database import SessionLocal
import os

load_dotenv()

router = APIRouter(prefix='/auth/register', tags=["auth"])


class RegisterRequestModel(BaseModel):
    email: str
    password: str

class RegisterResponseModel(BaseModel):
    message: str
    user_id: int
    token: str

@router.post("", response_model=RegisterResponseModel)
def register(request: RegisterRequestModel) -> RegisterResponseModel:
    db = SessionLocal()

    try:
        existing_user = db.query(User).filter(
            User.email == request.email
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="User already exists"
            )

        password_hash = hash_password(request.password)

        new_user = User(
            email=request.email,
            password_hash=password_hash
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        token = create_access_token(
            data={
                "user_id": new_user.id,
                "email": new_user.email
            },
            expires_minutes=int(
                os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
            )
        )

        return RegisterResponseModel(
            message="User registered successfully",
            user_id=new_user.id,
            token=token
        )

    finally:
        db.close()

    
    # """Handle user registration"""
    # if not request.email or not request.password:
    #     raise ValueError("Email and Password are required.")

    # existing_user = User.query.filter_by(email=request.email).first()

    # if existing_user:
    #     raise ValueError("User already exists.")

    # password_hash = hash_password(request.password)

    # new_user = User(email=request.email, password=password_hash)

    # new_user.save()

    # token = create_access_token(
    #     data={"user_id": new_user.id, "email": new_user.email},
    #     expires_minutes=os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
    # )

    # return RegisterResponseModel(
    #     message="User registered successfully.",
    #     user_id=new_user.id,
    #     token=token
    # )
