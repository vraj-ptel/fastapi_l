from app.db import Post, get_async_session, Comment
from app.schema import CommentBody, UserToken, UpdateComment
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.responses import JSONResponse
from app.routes.auth import get_current_user
import uuid
from typing import Annotated, Optional

app = APIRouter(prefix="/comments", tags=["Comments"])


@app.post("/create")
async def add_comments(
    comment: CommentBody,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    comment_to_post = Comment(
        text=comment.text,
        user_id=uuid.UUID(user["id"]),
        post_id=uuid.UUID(comment.post_id),
    )
    session.add(comment_to_post)
    await session.commit()
    await session.refresh(comment_to_post)
    return JSONResponse(
        content={"id": str(comment_to_post.id), "text": str(comment_to_post.text)},
        status_code=status.HTTP_201_CREATED,
    )


@app.patch("/edit/{id}")
async def update_comment(
    id:uuid.UUID,
    text:str,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Comment).where(
            Comment.id == id, Comment.user_id == uuid.UUID(user["id"])
        )
    )
    comment_db = result.scalar_one_or_none()
    if comment_db is None:
        raise HTTPException(
            detail="you can not edit this comment",
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
        )
    comment_db.text = text
    await session.commit()
    await session.refresh(comment_db)
    return JSONResponse(
        content={"id": str(comment_db.id), "text": str(comment_db.text)},
        status_code=status.HTTP_200_OK,
    )


@app.delete("/delete/{id}")
async def delete_comment(
    id: uuid.UUID,
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Comment).where(Comment.id == id, Comment.user_id == uuid.UUID(user["id"]))
    )
    comment = result.scalar_one_or_none()
    if comment is None:
        raise HTTPException(
            detail="comment is deleted or it is not your comment",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    await session.delete(comment)
    await session.commit()
    return JSONResponse(
        content={"message": "comment deleted successfully"},
        status_code=status.HTTP_200_OK,
    )
    
@app.get('/mine')
async def get_my_comments(
    user: Annotated[UserToken, Depends(get_current_user)],
    session: AsyncSession = Depends(get_async_session)
):
    result=await session.execute(select(Comment).where(Comment.user_id == uuid.UUID(user['id'])))
    comments=result.scalars().all()
    return JSONResponse(
        content=[
                {
                    "id": str(comment.id),
                    "text": str(comment.text),
                    "user_id": str(comment.user_id),
                    "post_id": str(comment.post_id),
                    "created_at": str(comment.created_at),
                }
                for comment in comments
            ],
        status_code=status.HTTP_200_OK
    )
