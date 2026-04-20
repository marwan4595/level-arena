from pydantic import BaseModel

class AddPlayerToMatchRequest(BaseModel):
    user_id: str
    
class MovePlayerRequest(BaseModel):
    player_id: str
    direction: str
    
class DamagePlayerRequest(BaseModel):
    player_id: str
    monster_instance_id: str
    damage: int