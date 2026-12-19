from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any
from datetime import datetime

from app.models import Comment
from app.dependencies import get_db, get_current_user
from app.models import Post, Comment, User
from app.schemas import CommentCreate, CommentOut, CommentUpdate

router = APIRouter(tags=["comments"])

@router.post("/posts/{post_id}/comments", response_model=CommentOut, status_code=201)
async def create_comment(post_id: int, comment: CommentCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if post is None:
        raise HTTPException(404, f"пост с id {post_id}, не найден")
    db_comment = Comment(
        post_id=post_id,
        text = comment.text,
        author = current_user.username,
        created_at = datetime.now().isoformat(),
        updated_at = datetime.now().isoformat()
    )
    db.add(db_comment)
    await db.commit()
    await db.refresh(db_comment)
    return db_comment

@router.get("/posts/{post_id}/comments", response_model=List[CommentOut])
async def get_comment(
    post_id: int,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
    ):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if post is None:
        raise HTTPException(404, f"пост с id {post_id}, не найден")

    result = await db.execute(select(Comment).where(Comment.post_id == post_id).order_by(Comment.created_at.asc()).limit(limit).offset(offset))
    comments = result.scalars().all()

    return comments

@router.patch("/comments/{comment_id}", response_model=CommentOut, status_code=201)
async def update_comment(comment_id: int, comment: CommentUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Comment).where(Comment.id == comment_id, Comment.author == current_user.username))
    db_comment = result.scalar_one_or_none()

    if db_comment is None:
        raise HTTPException(404, f"комментарий с id {comment_id}, не найден")
    
    data = comment.model_dump(exclude_unset=True)

    if len(data) == 0:
        raise HTTPException(400, "Ничего не поменялось")
    
    data["updated_at"] = datetime.now().isoformat()

    for key, value in data.items():
        setattr(db_comment, key, value)

    await db.commit()
    await db.refresh(db_comment)
    return db_comment

@router.delete("/comments/{comment_id}", status_code=200)
async def delete_comment(comment_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    result = await db.execute(select(Comment).where(Comment.id == comment_id, Comment.author == current_user.username))
    comment = result.scalar_one_or_none()

    if comment is None:
        raise HTTPException(404, f"комментарий с id {comment_id}, не найден")
    
    await db.delete(comment)
    await db.commit()
    return {
        "comment id": comment_id,
        "status": "deleted"
        }