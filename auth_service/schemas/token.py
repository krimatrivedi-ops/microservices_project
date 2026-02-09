from pydantic import BaseModel

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenValidationRequest(BaseModel):
    token: str    

class TokenValidationResponse(BaseModel):
    id: int
    # valid: bool
    # user_id: int | None = None
    # message: str = "Success"    
    