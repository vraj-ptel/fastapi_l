from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db import get_async_session,User
from app.routes.auth import get_current_user
from fastapi import APIRouter, HTTPException, status, Depends, Security
from fastapi.responses import JSONResponse
from app.db import User,Profile
from typing import Annotated
from app.schema import UserToken
import uuid

app=APIRouter(
    prefix='/user',
    tags=['User']
)

@app.get('/me')
async def get_me(user:Annotated[UserToken, Depends(get_current_user)]):
    return JSONResponse(
        content={
            'id':str(user.id),
            'email':user.email
        },
        status_code=status.HTTP_200_OK
    )
    
@app.post('/profile')
async def create_profile(bio:str,user:Annotated[UserToken, Depends(get_current_user)],session:AsyncSession=Depends(get_async_session)):
    profile=Profile(
        user_id=uuid.UUID(user['id']),
        bio=bio
    )
    session.add(profile)
    await session.commit()
    await session.refresh(profile)
    return JSONResponse(
        content={
            'message':'Profile created successfully'
        },
        status_code=status.HTTP_201_CREATED
    )
    
@app.patch('/profile')
async def update_profile(bio:str,user:Annotated[UserToken,Depends(get_current_user)],session:AsyncSession=Depends(get_async_session)):
    result=await session.execute(select(Profile).where(Profile.user_id==uuid.UUID(user['id'])))
    profile=result.scalar_one_or_none()
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Profile not found')
    profile.bio=bio
    await session.commit()
    await session.refresh(profile)
    return JSONResponse(
        content={
            'message':'Profile updated successfully'
        },
        status_code=status.HTTP_200_OK
    )
    
@app.get('/profile')
async def get_user_profile(user:Annotated[UserToken,Depends(get_current_user)],session:AsyncSession=Depends(get_async_session)):
    result=await session.execute(select(Profile).options(selectinload(Profile.user)).where(Profile.user_id==uuid.UUID(user['id'])))
    profile=result.scalar_one_or_none()
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Profile not found')
    return JSONResponse(
        content={
            'id':str(profile.id),
            'email':str(profile.user.email),
            'bio':profile.bio
        },
        status_code=status.HTTP_200_OK
    )