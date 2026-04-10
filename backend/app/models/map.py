class GameMap:
    def __init__(
        self,
        id,
        name,
        tmx_path
        ):
        self.id = id
        self.name = name
        self.tmx_path = tmx_path
        
    def map_info(self):
        return {
            "id": self.id,
            "name": self.name,
            "tmx_path": self.tmx_path
        }
        