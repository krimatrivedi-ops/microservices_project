import os
import httpx
from fastapi import FastAPI, Request, Depends, HTTPException
from starlette.responses import JSONResponse
from dotenv import load_dotenv
from dependencies.db import get_current_user

load_dotenv()

app = FastAPI(title="API Gateway")

AUTH_URL = os.getenv("AUTH_SERVICE_URL")
USER_URL = os.getenv("USER_SERVICE_URL")
TASK_URL = os.getenv("TASK_SERVICE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

# -------------------------
# API Routing
# -------------------------

@app.get("/")
def root():
    return {"gateway": "running"}


# ---- AUTH ----
@app.post("/auth/{path:path}")
async def auth_proxy(path: str, request: Request):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                request.method,
                f"{AUTH_URL}/auth/{path}",
                content=await request.body(),
                headers=request.headers
            )
        except httpx.ConnectError:
            raise HTTPException(503, "AUTH Service unavailable")
        except httpx.ReadTimeout:
            raise HTTPException(504, "AUTH Service timeout")
    try:
        data = response.json()
    except ValueError:
        data = {"detail": "Invalid response from USER Service"}

    return JSONResponse(status_code=response.status_code, content=data)

# ---- USER ----
@app.api_route("/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def user_proxy(path: str, request: Request, payload=Depends(get_current_user)):
    user_id = payload.get("sub") or payload.get("id")
    forwarded_headers = dict(request.headers)
    forwarded_headers["X-User-ID"] = str(user_id)
    forwarded_headers.pop("Authorization", None)

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                request.method,
                f"{USER_URL}/users/{path}",
                content=await request.body(),
                headers=forwarded_headers
            )
        except httpx.ConnectError:
            raise HTTPException(503, "USER Service unavailable")
        except httpx.ReadTimeout:
            raise HTTPException(504, "USER Service timeout")
    try:
        data = response.json()
    except ValueError:
        data = {"detail": "Invalid response from USER Service"}

    return JSONResponse(status_code=response.status_code, content=data)

# ---- TASK ----
@app.api_route("/tasks/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def task_proxy(path: str, request: Request, payload=Depends(get_current_user)):
    user_id = payload.get("sub") or payload.get("id")
    forwarded_headers = dict(request.headers)
    forwarded_headers["X-User-ID"] = str(user_id)
    forwarded_headers.pop("Authorization", None)

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                request.method,
                f"{TASK_URL}/tasks/{path}",
                content=await request.body(),
                headers=forwarded_headers,
                timeout=5.0
            )
        except httpx.ConnectError:
            raise HTTPException(503, "Task Service unavailable")
        except httpx.ReadTimeout:
            raise HTTPException(504, "Task Service timeout")
    
    try:
        data = response.json()
    except ValueError:
        data = {"detail": "Invalid response from Task Service"}

    return JSONResponse(status_code=response.status_code, content=data)
