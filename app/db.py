from sqlalchemy import Column,String,ForeignKey,DateTime,Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import relationship,DeclarativeBase,sessionmaker
import uuid
import datetime

# DATABASE_URL = "sqlite+aiosqlite:///./test.db"
DATABASE_URL = 'postgresql+asyncpg://postgres:password@localhost:5432/mydb'
SYNC_DATABSE_URL="postgresql://postgres:password@localhost:5432/mydb"
class Base(DeclarativeBase):
    pass


async_engine=create_async_engine(DATABASE_URL,echo=True)
async_session=async_sessionmaker(async_engine,expire_on_commit=False)

sync_engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

class User(Base):
    __tablename__='users'
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    email=Column(String,unique=True,nullable=False)
    password=Column(String,nullable=False)
    created_at=Column(DateTime,default=datetime.datetime.utcnow)
    
    posts=relationship('Post', back_populates='user',cascade='all, delete-orphan')
    profile=relationship('Profile', back_populates='user', uselist=False,cascade='all, delete-orphan')
    comments=relationship('Comment', back_populates='user',cascade='all, delete-orphan')
    
class Post(Base):
    __tablename__='posts'
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    title=Column(String(500))
    created_at=Column(DateTime,default=datetime.datetime.utcnow)
    
    user_id=Column(UUID(as_uuid=True), ForeignKey('users.id'),nullable=False,index=True)
    
    user = relationship('User', back_populates='posts')
    comments=relationship('Comment', back_populates='post')
    
class Comment(Base):
    __tablename__='comments'
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    text=Column(String(500))
    created_at=Column(DateTime,default=datetime.datetime.utcnow)
    
    post_id=Column(UUID(as_uuid=True), ForeignKey('posts.id'),nullable=False,index=True)
    user_id=Column(UUID(as_uuid=True), ForeignKey('users.id'),nullable=False,index=True)
    
    user=relationship('User', back_populates='comments')
    post=relationship('Post', back_populates='comments')
    
class Profile(Base):
    __tablename__='profile'
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    bio=Column(String(500))
    age=Column(Integer(),nullable=True)
    website=Column(String(250),nullable=True)
    
    user_id=Column(UUID(as_uuid=True),ForeignKey('users.id'),nullable=False,index=True)
    user=relationship('User',back_populates='profile')
    
async def create_db_and_table():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print('Database and table created successfully.')
        
async def get_async_session():
    async with async_session() as session:
        yield session
        
def get_sync_session():
    with sessionmaker(bind=sync_engine,expire_on_commit=False)() as session:
        yield session