from pydantic import BaseModel

class CreateMatchRequest(BaseModel):
    token: str
    is_public: bool
    max_players: int