from app.database import AsyncSessionLocal
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError
from typing import AsyncGenerator
from app.models import User
from app.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
           yield session
        finally:
           await session.close()

async def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: AsyncSession = Depends(get_db)
    ) -> User:
    try:
        username = decode_token(token)
    except JWTError:
        raise HTTPException(401, f"Токен не распознан")
    result = await db.execute(select(User).where(User.username == username["sub"]))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(401, f"пользователь не найден")
    return user