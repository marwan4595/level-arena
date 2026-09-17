class GameMap:
    """
    Une carte de jeu : grille de caracteres (mur/sol/vide/spawns) plus ses dimensions.
    layout est la source de verite ; monster_spawns est derive de layout au chargement.
    """
    def __init__(
        self,
        map_id,
        name,
        layout,
        tmx_path = None,
        monster_spawns=None
        ):
        self.map_id = map_id
        self.name = name
        self.layout = layout
        self.tmx_path = tmx_path
        self.monster_spawns = monster_spawns or []

        self.height = len(layout)
        self.width = len(layout[0]) if layout else 0

    def map_info(self):
        return {
            "id": self.map_id,
            "name": self.name,
            "tmx_path": self.tmx_path,
            "width": self.width,
            "height": self.height,
            "layout": self.layout,
            "monster_spawns": self.monster_spawns,
        }

    def is_position_valid(self, x, y):
        """True si (x, y) est dans les limites de la map et n'est pas un mur."""
        if y < 0 or y >= self.height:
            return False

        if x < 0 or x >= self.width:
            return False

        tile = self.layout[y][x]

        return tile != "#"

    def get_spawn_position(self):
        for y, row in enumerate(self.layout):
            for x, tile in enumerate(row):
                if tile == "S":
                    return (x,y)

        return None
