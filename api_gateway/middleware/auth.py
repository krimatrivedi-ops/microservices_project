from dotenv import load_dotenv
import os
from fastapi import Request, HTTPException
from jose import jwt
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

def get_current_user(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing token")

    try:
        token = auth_header.split(" ")[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload # { "user_id": ..., "exp": ... }
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")