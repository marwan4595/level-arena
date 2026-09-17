class MonsterType:
    """Le gabarit d'un type de monstre (goblin, orc, slime...) : ses stats de base, reutilisees par chaque instance."""
    def __init__(
        self,
        monster_type_id,
        name,
        base_hp,
        base_damage,
        speed,
        score_value
        ):
        self.monster_type_id = monster_type_id
        self.name = name
        self.base_hp = base_hp
        self.base_damage = base_damage
        self.speed = speed
        self.score_value = score_value

    def monster_type_info(self):
        return {
            "monster_type_id": self.monster_type_id,
            "name": self.name,
            "base_hp": self.base_hp,
            "base_damage": self.base_damage,
            "speed": self.speed,
            "score_value": self.score_value
        }
