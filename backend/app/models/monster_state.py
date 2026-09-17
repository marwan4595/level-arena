from enum import Enum

class MonsterState(str, Enum):
    """Etat d'IA d'un monstre a un instant donne, calcule a chaque tick (voir Match.update_monsters)."""
    IDLE = "idle"
    CHASING = "chasing"
    ATTACKING = "attacking"
    DEAD = "dead"