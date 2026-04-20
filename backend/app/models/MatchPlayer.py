from backend.app.config import DEFAULT_PLAYERS_HP
from backend.app.config import DEFAULT_SPAWN_X
from backend.app.config import DEFAULT_SPAWN_Y

class MatchPlayer:
    def __init__(
        self,
        player_id,
        user,
        x = DEFAULT_SPAWN_X,
        y = DEFAULT_SPAWN_Y,
        hp = DEFAULT_PLAYERS_HP,
        score = 0,
        is_alive = True,    
    ):
        self.player_id = player_id
        self.user = user
        self.x = x
        self.y = y
        self.hp = hp
        self.score = score
        self.is_alive = is_alive
    
    def player_info(self):
        return {
            "player_id": self.player_id,
            "player_username": self.user.username,
            "position_x": self.x,
            "position_y": self.y,
            "player_hp": self.hp,
            "player_score": self.score,
            "is_alive": self.is_alive
        }
        
    def move(self, direction):
        match direction:
            case "up":
                self.y -= 1 # deplacement ecran de pygame en temps normal c'est l'inverse (+= 1)
                return True
            case "down":
                self.y += 1
                return True
            case "left":
                self.x -= 1
                return True
            case "right":
                self.x += 1
                return True
            case _:
                return False
            
    def is_dead(self):
        if not self.is_alive or self.hp <= 0:
            return True
        return False
    
    def take_damage(self, amount):
        if self.is_dead():
            return False
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        return True