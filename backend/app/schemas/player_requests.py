from pydantic import BaseModel

class AddPlayerToMatchRequest(BaseModel):
    player_id: str
    
class MovePlayerRequest(BaseModel):
    player_id: str
    direction: str