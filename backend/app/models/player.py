from config import DEFAULT_PLAYER_HP
from config import DEFAULT_SPAWN_X
from config import DEFAULT_SPAWN_Y

class Player:
    def __init__(
        self,
        player_id,
        username,
        x = DEFAULT_SPAWN_X,
        y = DEFAULT_SPAWN_Y,
        hp = DEFAULT_PLAYER_HP,
        is_alive = True    
    ):
        self.player_id = player_id
        self.username = username
        self.x = x
        self.y = y
        self.hp = hp
        self.is_alive = is_alive
    