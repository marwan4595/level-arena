class GameMap:
    def __init__(
        self,
        map_id,
        name,
        tmx_path,
        ):
        self.map_id = map_id
        self.name = name
        self.tmx_path = tmx_path
        
    def map_info(self):
        return {
            "id": self.map_id,
            "name": self.name,
            "tmx_path": self.tmx_path
        }
    
    def can_move_to(self, x, y):
        return True
        