import httpx
from fastapi import Request, HTTPException
from core.config import settings

async def get_current_user(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing token")

    token = auth_header.split(" ")[1]

    # Call Auth Service
    async with httpx.AsyncClient() as client:
        response = await client.post(settings.AUTH_SERVICE_URL + "/auth/validate-token", json={"token": token})

    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid token")

    data = response.json()
    return data.get("id")