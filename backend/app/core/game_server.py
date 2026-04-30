from backend.app.config import MAX_PLAYERS_PER_MATCH
from backend.app.models.User import User
from backend.app.models.map import GameMap
from backend.app.models.match import Match
import uuid
import random

class GameServer:
    def __init__(
        self,
        matches_by_id = None,
        maps_by_id = None,
        users_by_id = None,
        monster_type_by_id = None,
        sessions_by_token = None,
        active_match_by_user_id = None
        ):
        if matches_by_id is None:
            matches_by_id = {}
            
        if maps_by_id is None:
            maps_by_id = {}
            
        if users_by_id is None:
            users_by_id = {}
            
        if monster_type_by_id is None:
            monster_type_by_id = {}
        
        if sessions_by_token is None:
            sessions_by_token = {}
            
        if active_match_by_user_id is None:
            active_match_by_user_id = {}
        
        self.matches_by_id = matches_by_id
        self.maps_by_id = maps_by_id
        self.users_by_id = users_by_id
        self.monster_type_by_id = monster_type_by_id
        self.sessions_by_token = sessions_by_token
        self.active_match_by_user_id = active_match_by_user_id
        
    def create_session(self, user):
        token = str(uuid.uuid4())
        self.sessions_by_token[token] = user
        return token
    
    def remove_session(self, token):
        if token in self.sessions_by_token:
            user = self.get_user_by_token(token)
            self.sessions_by_token.pop(token)
            return user
        return None
    
    def get_user_by_token(self, token):
        if token in self.sessions_by_token:
            return self.sessions_by_token[token]
        return None
        
        
    def create_match(self, match_id, owner_user_id, is_public=None, max_players=None, seed=None):
        if match_id in self.matches_by_id:
            return None

        if seed is None:
            seed = random.randint(1, 2_147_483_647)
        
        new_match = Match(
            match_id=match_id,
            owner_user_id=owner_user_id,
            is_public=is_public if is_public is not None else True,
            max_players=max_players if max_players is not None else MAX_PLAYERS_PER_MATCH,
            seed=seed
        )
        self.matches_by_id[match_id] = new_match
        return new_match
        
    def get_match(self, match_id):
        if (match_id in self.matches_by_id):
            return self.matches_by_id[match_id]
        else:
            return None
        
    def create_map(self, map):
        if(map.map_id in self.maps_by_id):
            return self.maps_by_id[map.map_id]
        else:
            game_map = GameMap(map.map_id, map.name, map.tmx_path)
            self.maps_by_id[map.map_id] = game_map
            return game_map
        
    def get_map(self, map_id):
        if (map_id in self.maps_by_id):
            return self.maps_by_id[map_id]
        else:
            return None
        
    def create_user(self, user):
        if user.user_id in self.users_by_id:
            return None
        else:
            user = User(user.user_id, user.username)
            self.users_by_id[user.user_id] = user
            return user
        
    def get_user(self, user_id):
        if(user_id in self.users_by_id):
            return self.users_by_id[user_id]
        else:
            return None
        
    def create_monster_type(self, monster_type):
        if monster_type.monster_type_id in self.monster_type_by_id:
            return self.monster_type_by_id[monster_type.monster_type_id]
        
        self.monster_type_by_id[monster_type.monster_type_id] = monster_type
        return monster_type
    
    def get_monster_type(self, monster_type_id):
        if monster_type_id in self.monster_type_by_id:
            return self.monster_type_by_id[monster_type_id]
        return None
    
    def get_active_match_for_user(self, user_id):
        if user_id not in self.active_match_by_user_id:
            return None
        return self.get_match(self.active_match_by_user_id[user_id])
    
    def set_active_match_for_user(self, user_id, match_id):
        self.active_match_by_user_id[user_id] = match_id
        
    def clear_active_match_for_user(self, user_id):
        if user_id in self.active_match_by_user_id:
            self.active_match_by_user_id.pop(user_id)
    
    def clear_active_match_for_all_user(self):
        self.active_match_by_user_id.clear()
    