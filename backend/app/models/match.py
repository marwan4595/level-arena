from backend.app.config import MAX_PLAYERS_PER_MATCH

class Match:
    def __init__(
        self,
        match_id,
        max_players = MAX_PLAYERS_PER_MATCH,
        players_by_id = None,
        started = False,
        game_map = None
    ):
        if players_by_id is None:
            players_by_id = {}
            
        self.match_id = match_id
        self.max_players = max_players
        self.players_by_id = players_by_id
        self.started = started
        self.game_map = game_map
        
    def add_player(self, player):
        
        if(self.is_full()):
            return False
        
        if( player.player_id in self.players_by_id):
            return False
            
        self.players_by_id[player.player_id] = player
        return True
        

    def is_full(self):
        return len(self.players_by_id) >= self.max_players
    
    def match_info(self):
        return {
            "match_id": self.match_id,
            "max_players": self.max_players,
            "players_count": len(self.players_by_id),
            "players": [player.player_info() for player in self.players_by_id.values()],
            "started": self.started,
            "game_map": "" if self.game_map is None else self.game_map.map_info()
        }
        
    def can_start(self):
        return not self.started and len(self.players_by_id) > 0 and self.game_map is not None
    
    def start_match(self):
        if not self.can_start():
            return False
        
        self.started = True
        return True
    
    def move_player(self, player_id, direction):
        if not self.started or player_id not in self.players_by_id:
            return False
        
        player = self.players_by_id[player_id]
        
        return player.move(direction)
    
    def assign_map(self, game_map):
        if self.started:
            return False
        self.game_map = game_map
        return True
        
        