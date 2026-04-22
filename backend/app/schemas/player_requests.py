from pydantic import BaseModel

class AddPlayerToMatchRequest(BaseModel):
    token: str
    
class MovePlayerRequest(BaseModel):
    player_id: str
    direction: str
    
class DamagePlayerRequest(BaseModel):
    player_id: str
    monster_instance_id: str