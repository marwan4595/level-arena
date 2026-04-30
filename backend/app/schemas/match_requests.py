from pydantic import BaseModel

class CreateMatchRequest(BaseModel):
    token: str
    is_public: bool | None = None
    max_players: int | None = None
    seed: int | None = None
    
class SaveMatchRequest(BaseModel):
    match_id: str
    token: str
    