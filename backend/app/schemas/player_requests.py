from pydantic import BaseModel

class CreatePlayerRequest(BaseModel):
    player_id: str
    username: str
    
class MovePlayerRequest(BaseModel):
    player_id: str
    direction: str