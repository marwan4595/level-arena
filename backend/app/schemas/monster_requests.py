from pydantic import BaseModel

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
    current_state: str