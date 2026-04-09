from backend.app.config import DEFAULT_PLAYERS_HP
from backend.app.config import DEFAULT_SPAWN_X
from backend.app.config import DEFAULT_SPAWN_Y

class Player:
    def __init__(
        self,
        player_id,
        username,
        x = DEFAULT_SPAWN_X,
        y = DEFAULT_SPAWN_Y,
        hp = DEFAULT_PLAYERS_HP,
        is_alive = True    
    ):
        self.player_id = player_id
        self.username = username
        self.x = x
        self.y = y
        self.hp = hp
        self.is_alive = is_alive
    