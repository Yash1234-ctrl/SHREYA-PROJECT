from datetime import datetime

from fastapi import APIRouter, HTTPException
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr

from db import db

router = APIRouter()

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
users = db.Users

class SignupRequest(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class AuthResponse(BaseModel):
    message: str
    username: str | None = None
    email: EmailStr | None = None
    user_id: str | None = None


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return pwd_context.verify(password, hashed_password)


@router.post('/signup', response_model=AuthResponse)
def signup(payload: SignupRequest):
    existing = users.find_one({'email': payload.email})
    if existing:
        raise HTTPException(status_code=400, detail='Email already registered')

    user = {
        'username': payload.username,
        'email': payload.email,
        'password': hash_password(payload.password),
        'created_at': datetime.utcnow(),
    }
    result = users.insert_one(user)
    return AuthResponse(
        message='Signup successful',
        username=payload.username,
        email=payload.email,
        user_id=str(result.inserted_id),
    )


@router.post('/login', response_model=AuthResponse)
def login(payload: LoginRequest):
    user = users.find_one({'email': payload.email})
    if not user or not verify_password(payload.password, user['password']):
        raise HTTPException(status_code=401, detail='Invalid email or password')

    return AuthResponse(
        message='Login successful',
        username=user['username'],
        email=user['email'],
        user_id=str(user['_id']),
    )
