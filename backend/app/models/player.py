from config import DEFAULT_PLAYER_HP
from config import DEFAULT_SPAWN_X
from config import DEFAULT_SPAWN_Y

class Player :
    def __init__(self, player_id, username, x, y, hp, is_alive):
        self.player_id = player_id
        self.username = username
        self.x = x = DEFAULT_SPAWN_X
        self.y = y = DEFAULT_SPAWN_Y
        self.hp = hp = DEFAULT_PLAYER_HP
        self.is_alive = is_alive = True
    