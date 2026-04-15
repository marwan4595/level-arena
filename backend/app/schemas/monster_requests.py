from pydantic import BaseModel

from backend.app.models.monster_state import MonsterState

class CreateMonsterTypeRequest(BaseModel):
    monster_type_id: str
    name: str
    base_hp: int
    base_damage: int
    speed: float
    score_value: int
    
class SpawnMonsterInstanceRequest(BaseModel):
    monster_instance_id: str
    x: int
    y: int
    current_state: MonsterState
    
class DamageMonsterRequest(BaseModel):
    player_id: str
    monster_instance_id: str
    damage: int