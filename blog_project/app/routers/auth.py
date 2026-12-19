from app.security import get_password_hash, verify_password, create_access_token
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime

from app.dependencies import get_db
from app.models import User
from app.schemas import UserCreate, UserOut

router = APIRouter(
    tags=["Auth"])

@router.post("/registr", response_model=UserOut, status_code=201)
async def registration_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    hashed_password = get_password_hash(user.hashed_password)
    user_db = User(
        username = user.username,
        hashed_password = hashed_password,
        created_at = datetime.now().isoformat()
    )

    db.add(user_db)
    await db.commit()
    await db.refresh(user_db)
    return user_db

@router.post("/login")
async def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(401, f"Пользователь {form_data.username} не найден")
    
    hashed_password = str(user.hashed_password)

    if not verify_password(form_data.password, hashed_password):
        raise HTTPException(401, "Пароль веден неверно")
    
    token = create_access_token({"sub": user.username})
    
    return {"access_token": token, "token_type": "bearer"}
    