from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class BlogCreate(BaseModel):
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)

class BlogUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class BlogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    content: str
    author: str
    created_at: datetime
    updated_at: datetime


class CommentCreate(BaseModel):
    text: str = Field(min_length=1)

class CommentUpdate(BaseModel):
    text: Optional[str] = None

class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    post_id: int
    text: str
    author: str
    created_at: datetime
    updated_at: datetime

class UserCreate(BaseModel):
    username: str
    hashed_password: str

class UserOut(BaseModel):
    username: str
    created_at: datetime
    is_active: bool
