from backend.app.config import MAX_PLAYERS_PER_MATCH
from backend.app.models.User import User
from backend.app.models.map import GameMap
from backend.app.models.match import Match
import uuid
import random

from backend.app.models.monster_instance import MonsterInstance
from backend.app.models.monster_type import MonsterType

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
        
        map_data = getattr(map, "map_data", None)
        
        if map_data:
            layout = map_data.get("layout", [])
            monster_spawns = map_data.get("monster_spawns", [])
        else:
            layout = getattr(map, "layout", [])
            monster_spawns = getattr(map, "monster_spawns", [])
            
        game_map = GameMap(
            map_id=map.map_id,
            name=map.name,
            layout=layout,
            tmx_path=map.tmx_path,
            monster_spawns=monster_spawns
        )
        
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
        
    def seed_demo_data(self):
        created_maps = []
        created_monster_types = []
        demo_monster_types = [
            MonsterType ( "goblin", "Goblin", 30, 5, 1.0, 50 ),
            MonsterType ( "orc", "Orc", 60, 10, 0.8, 100 ),
            MonsterType ( "slime", "Slime", 20, 3, 0.6, 25 )
        ]
        
        if "demo_arena" not in self.maps_by_id:
                demo_layout = [
                    "##########",
                    "#........#",
                    "#...S....#",
                    "#........#",
                    "##########",
                ]
                
                demo_monster_spawns = [
                    {
                        "x": 2,
                        "y": 1,
                        "allowed_types": ["goblin", "slime"]
                    },
                    {
                        "x": 7,
                        "y": 3,
                        "allowed_types": ["orc"]
                    }
                ]
                game_map = self.create_map(GameMap(
                    map_id="demo_arena",
                    name="Arène de démonstration",
                    layout=demo_layout,
                    tmx_path=None,
                    monster_spawns=demo_monster_spawns
                    ))
                created_maps.append(game_map.map_info())
        
        for monster_type in demo_monster_types:
            if monster_type.monster_type_id not in self.monster_type_by_id:
                monster_type_created = self.create_monster_type(monster_type)
                created_monster_types.append(monster_type_created.monster_type_info())
                
        return {
            "created_maps": created_maps,
            "created_monster_types": created_monster_types,
            "maps_count": len(self.maps_by_id),
            "monster_types_count": len(self.monster_type_by_id)
        }
    
    def load_match(self, match):
        if match.match_id in self.matches_by_id:
            return None

        self.matches_by_id[match.match_id] = match
        return match
    
    def remove_match(self, match_id):
        return self.matches_by_id.pop(match_id, None)
    
    def list_public_waiting_matches(self):
        matches_free = []

        for match in self.matches_by_id.values():
            is_joinable = (
                match.is_public
                and match.status == "waiting"
                and len(match.players_by_id) < match.max_players
            )

            if is_joinable:
                matches_free.append(match.match_info())

        return matches_free
    
    def spawn_monsters_from_map(self, match):
        if match.game_map is None:
            return False
        
        monster_spawns = match.game_map.monster_spawns
        
        random_generator = random.Random(match.seed)
        
        for spawn in monster_spawns:
            x = spawn.get("x")
            y = spawn.get("y")
            allowed_types = spawn.get("allowed_types", [])
            
            if x is None or y is None:
                return False
            
            if not allowed_types:
                return False
            
            if not match.is_position_free(x, y):
                return False
            
            monster_type_id = random_generator.choice(allowed_types)
            
            monster_type = self.monster_type_by_id.get(monster_type_id)
            
            if monster_type is None:
                print("Type de monstre absent en mémoire :", monster_type_id)
                print("Types disponibles en mémoire :", self.monster_type_by_id.keys())
                return False
            
            monster_instance = MonsterInstance(
                monster_instance_id=f"monster_{uuid.uuid4().hex[:8]}",
                monster_type=monster_type,
                x=x,
                y=y,
            )
            
            monster_added = match.add_monster_instance(monster_instance)
            
            if not monster_added:
                return False
        
        return True
    
    def update_started_matches_monsters(self):
        updated_matches = []
        
        for match in list(self.matches_by_id.values()): #Le list(...) évite une erreur si matches_by_id change pendant la boucle
            if match.status != "started":
                continue
            
            updated = match.update_monsters()
            
            if updated:
                updated_matches.append(match)
                
        return updated_matches
