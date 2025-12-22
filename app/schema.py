from pydantic import BaseModel,EmailStr

class PostBody(BaseModel):
    title:str
class UpdateComment(BaseModel):
    id:str
    text:str
class CommentBody(BaseModel):
    text:str
    post_id:str
class PostToUpdate(BaseModel):
    id:str
    title:str
class UserToken(BaseModel):
    id:str
    email:EmailStr
class UserBase(BaseModel):
    id:str
    email:EmailStr
    created_at:str
    
class PostBase(BaseModel):
    id:str
    title:str
    created_at:str
    user_id:str
    
class CommentBase(BaseModel):
    id:str
    text:str
    created_at:str
    
class ProfileBase(BaseModel):
    id:str
    bio:str
    
class RegisterUser(BaseModel):
    email:EmailStr
    password:str