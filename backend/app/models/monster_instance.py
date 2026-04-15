from backend.app.models.monster_type import MonsterType
from backend.app.models.monster_state import MonsterState


class MonsterInstance:
    def __init__(
        self,
        monster_instance_id,
        monster_type,
        x,
        y,
        current_state = MonsterState.IDLE,
        ):
        self.monster_instance_id = monster_instance_id
        self.monster_type = monster_type
        self.x = x
        self.y = y
        self.current_hp = MonsterType.base_hp
        self.current_state = current_state
        
    def monster_instance_info(self):
        return {
            "monster_instance_id": self.monster_instance_id,
            "monster_type": self.monster_type.name,
            "pos_x": self.x,
            "pos_y": self.y,
            "current_hp": self.current_hp,
            "current_state": self.current_state.value
        }