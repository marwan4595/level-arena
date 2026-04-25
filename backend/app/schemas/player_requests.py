from pydantic import BaseModel

class AddPlayerToMatchRequest(BaseModel):
    token: str
    
class MovePlayerRequest(BaseModel):
    token: str
    direction: str
    
class DamagePlayerRequest(BaseModel):
    player_id: str
    monster_instance_id: str

class PlayerQuitMatchRequest(BaseModel):
    token: str