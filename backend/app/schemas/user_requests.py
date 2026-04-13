from pydantic import BaseModel

class CreateUserRequest(BaseModel):
    user_id: str
    username: str

class LoginRequest(BaseModel):
    user_id: str