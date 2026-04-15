from enum import Enum

class MonsterState(str, Enum):
    IDLE = "idle"
    CHASING = "chasing"
    ATTACKING = "attacking"
    DEAD = "dead"