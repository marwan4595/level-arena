from pydantic import BaseModel

class createMonsterTypeRequest(BaseModel):
    monster_type_id: str
    name: str
    base_hp: str
    base_damage: str
    speed: str
    score_value: str