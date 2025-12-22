from app.db import Post, get_async_session,Comment
from app.schema import PostBody, UserToken, PostToUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.responses import JSONResponse
from app.routes.auth import get_current_user
import uuid
from typing import Annotated, Optional

app = APIRouter(prefix="/post", tags=["Post"])


@app.post("/create")
async def create_post(
    post: PostBody,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    post_to_post = Post(title=post.title, user_id=uuid.UUID(user["id"]))
    session.add(post_to_post)
    await session.commit()
    await session.refresh(post_to_post)
    return JSONResponse(
        content={"id": str(post_to_post.id), "title": str(post_to_post.title)},
        status_code=status.HTTP_201_CREATED,
    )


@app.patch("/update")
async def upadate_post(
    post_body: PostToUpdate,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Post).where(Post.id == uuid.UUID(post_body.id))
    )
    post = result.scalar_one_or_none()
    if post is None:
        raise HTTPException(
            detail="post not found", status_code=status.HTTP_404_NOT_FOUND
        )
    post.title = post_body.title
    session.commit()
    session.refresh(post)
    return JSONResponse(
        content={"id": str(post.id), "title": str(post.title)},
        status_code=status.HTTP_200_OK,
    )


@app.get("/")
async def get_my_possts(
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Post)
        .options(selectinload(Post.comments).options(selectinload(Comment.user)))
        .where(Post.user_id == uuid.UUID(user["id"]))
    )
    posts = result.scalars().all()
    
    modified_posts = [
        {
            "id": str(post.id),
            "title": str(post.title),
            "comments": [
                {
                    "id": str(comment.id),
                    "text": str(comment.text),
                    "user_email":str(comment.user.email),
                    "created_at": str(comment.created_at),
                }
                for comment in post.comments
            ],
            "created_at": str(post.created_at),
        }
        for post in posts
    ]
    return JSONResponse(content=modified_posts, status_code=status.HTTP_200_OK)


@app.get("/{id}")
async def get_post_by_id(
    id: uuid.UUID,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Post).options(selectinload(Post.comments)).where(Post.id == id)
    )
    post = result.scalar_one_or_none()
    if post is None:
        raise HTTPException(
            detail="Post not found", status_code=status.HTTP_404_NOT_FOUND
        )
    return JSONResponse(
        content={
            "id": str(post.id),
            "title": str(post.title),
            "comments": [
                {
                    "id": str(comment.id),
                    "text": str(comment.text),
                    "created_at": str(comment.created_at),
                }
                for comment in post.comments
            ],
            "created_at": str(post.created_at),
        },
        status_code=status.HTTP_200_OK,
    )


@app.delete("/{id}")
async def delete_post(
    id: uuid.UUID,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(select(Post).where(Post.id == id))
    post = result.scalar_one_or_none()
    if post is None:
        raise HTTPException(
            detail="Post not found", status_code=status.HTTP_404_NOT_FOUND
        )
    await session.delete(post)
    await session.commit()
    return JSONResponse(
        content={"message": "Post deleted successfully"}, status_code=status.HTTP_200_OK
    )
