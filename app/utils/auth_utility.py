import bcrypt
from dotenv import load_dotenv

load_dotenv()
import os
from datetime import datetime, timedelta
from jose import jwt, JWTError


SECRET_KEY = os.getenv("SECRET_KEY")  # Change this to a random secret key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=10)
    hashed_password = bcrypt.hashpw(password_bytes, salt)
    return hashed_password.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"), hashed_password.encode("utf-8")
    )


def generate_jwt_token(data: dict, time_stamp: timedelta | None = None) -> str:
    to_encode = data.copy()
    if time_stamp:
        expire = datetime.utcnow() + time_stamp
    else:
        expire = datetime.utcnow() + timedelta(minutes=3600)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt  

def verify_jwt_token (token:str) -> dict :
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=ALGORITHM)
        return payload
    except JWTError:
        return None
