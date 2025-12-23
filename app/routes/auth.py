from fastapi import APIRouter, HTTPException, status, Depends, Security,Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db import get_async_session,User
from typing import Annotated, Optional
from app.utils.auth_utility import hash_password, verify_password,generate_jwt_token,verify_jwt_token
import uuid
from app.schema import RegisterUser,UserToken
from app.tasks import send_email

app = APIRouter(prefix="/auth", tags=["Auth"])

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    token: Annotated[Optional[HTTPAuthorizationCredentials], Security(bearer_scheme)],
    session: AsyncSession = Depends(get_async_session),
):
    credential_error=HTTPException (
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='invalid authorization credentials',
        headers={'WWW-Authenticate':'Bearer'}
    )
    if not token:
        raise credential_error
    payload=verify_jwt_token(token.credentials)
    
    if payload is None:
        raise credential_error
    
    user_id=payload.get('id')
    if not user_id:
        raise credential_error
    
    result=await session.execute(select(User).where(User.id == uuid.UUID(user_id)))
    
    user=result.scalar_one_or_none()
    
    if user is None:
        raise credential_error
    return {
        'id':str(user.id),
        'email':user.email
    }
    


@app.post("/login")
async def login(user:RegisterUser,request:Request,session: AsyncSession = Depends(get_async_session)):
    result=await session.execute(select(User).where(User.email == user.email))
    db_user=result.scalar_one_or_none()
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Invalid email or password'
        )
    if not verify_password(user.password,db_user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Invalid email or password'
        )
    access_token=generate_jwt_token({'id':str(db_user.id),'email':str(db_user.email)})
    return JSONResponse(
        content={'access_token':access_token, 'token_type':'bearer'},
        status_code=status.HTTP_200_OK
    )

@app.post('/register')
async def register(user:RegisterUser,session: AsyncSession = Depends(get_async_session)):
    result=await session.execute(select(User).where(User.email==user.email))
    existing_user=result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Email already registered'
        )
    
    hashed_password=hash_password(user.password)
    
    new_user=User(
        email=user.email,
        password=hashed_password
    )
    task = send_email.delay(user.email, 'Welcome! Your account has been created.', 'Account Registration')
    print('task',task)
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    
    return JSONResponse(
        content={"message":"User registered successfully","task_id":task.id},
        status_code=status.HTTP_201_CREATED
    )


