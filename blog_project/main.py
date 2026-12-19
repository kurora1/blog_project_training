from fastapi import FastAPI
from app.models import Post, Comment, User
from app.routers import posts, comments, auth


app = FastAPI(title="Blog API")

app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(auth.router)
