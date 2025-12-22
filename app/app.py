from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from app.db import create_db_and_table
from app.routes import auth, user,post,comments
from fastapi.middleware.cors import CORSMiddleware
import json
import datetime
import time
import asyncio


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_table()
    yield


app = FastAPI(lifespan=lifespan)

app.middleware(
    CORSMiddleware(
        app=app,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
    )
)

app.include_router(auth.app)
app.include_router(user.app)
app.include_router(post.app)
app.include_router(comments.app)


@app.get('/ping')
async def health_check():
    return {
        'success':True,
        'message':'Pong'
    }

async def generate_json_response():
    for i in range(10):
        await asyncio.sleep(1)
        r={
            "id":i,
            "text":f"text for id {i}",
            "created_at":time.time()
        }
        
        yield f"data : {json.dumps(r)}\n\n"
        
    
@app.get('/stream')
async def get_stream_response():
    return StreamingResponse(
        content=generate_json_response(),
        media_type="text/event-stream"
    )
