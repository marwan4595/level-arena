from pydantic import BaseModel

class CreateUserRequest(BaseModel):
    user_id: str
    username: str
    password: str

class LoginRequest(BaseModel):
    user_id: str
    password: str
    
class LogoutRequest(BaseModel):
    token: str
    
class GetProfilRequest(BaseModel):
    token: str