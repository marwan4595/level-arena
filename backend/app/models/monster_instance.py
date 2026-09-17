from backend.app.models.monster_state import MonsterState


class MonsterInstance:
    """
    Un monstre precis, vivant dans un match (position, pv, etat d'IA).
    Distinct de MonsterType : MonsterType est le gabarit (stats de base), ceci est une instance en jeu.
    """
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
        self.current_hp = monster_type.base_hp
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

    def is_dead(self):
        if self.current_state == MonsterState.DEAD or self.current_hp <= 0:
            return True
        return False

    def take_damage(self, amount):
        """Retire des pv au monstre ; le marque mort s'il tombe a 0."""
        if self.is_dead():
            return False
        self.current_hp -= amount

        if self.current_hp <= 0:
            self.current_hp = 0
            self.current_state = MonsterState.DEAD
        return True

    def move_to(self, x, y):
        self.x = x
        self.y = y
