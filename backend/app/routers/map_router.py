from fastapi import APIRouter, Depends


from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal, get_db
from backend.app.db.repositories import delete_waiting_match_db, create_monster_instance_db, delete_match_player_db, get_monster_instance_db_by_id, list_match_player_dbs_by_match, list_monster_instance_dbs_by_match, list_saved_match_dbs_by_owner, save_monster_instance_state, update_match_end_state, update_match_player_state, update_match_reload_state, update_match_save_state, update_match_start_state, create_user_session, delete_session, get_match_db_by_id, get_match_player_db, get_user_by_id, create_user, get_user_by_token, get_map_by_id, list_game_maps, create_game_map, update_game_map_layout, get_monster_type_by_id, list_monster_type_dbs, create_monster_type_db, create_match_db, create_match_player_db, update_match_map_id, update_monster_instance_state, update_user_score
from backend.app.models.User import User
from backend.app.models.map import GameMap
from backend.app.schemas.map_requests import CreateMapRequest
from backend.app.core.game_server_instance import game_server


map_router = APIRouter()

@map_router.post("/create_map")
def create_map(data:CreateMapRequest, db:Session = Depends(get_db)):
    existing_map = get_map_by_id(db, data.map_id)
    if existing_map :
        raise HTTPException(status_code=400, detail="La map existe déjà.")

    map_data = None
    width = None
    height = None
    if data.layout:
        # monster_spawns n'est pas stocké : il est recalculé à partir du layout
        # à chaque chargement de la map (voir assign_map_to_match, reload_saved_match)
        map_data = {
            "layout": data.layout,
        }
        width = len(data.layout[0]) if data.layout else 0
        height = len(data.layout)

    created_map_db = create_game_map(
        db,
        data.map_id,
        data.name,
        data.tmx_path,
        width=width,
        height=height,
        map_data=map_data,
    )
    return created_map_db.map_info()

@map_router.get("/list_maps")
def list_maps(db:Session = Depends(get_db)):
    maps = list_game_maps(db)
    
    return [game_map.map_info() for game_map in maps]

@map_router.get("/get_map/{map_id}")
def get_map(map_id, db:Session = Depends(get_db)):
    
    existing_map = get_map_by_id(db, map_id)
    
    if existing_map is None:
        raise HTTPException(status_code=404, detail="La map n'existe pas.")
    
    return existing_map.map_info()

@map_router.post("/assign_map_to_match/{match_id}/{map_id}")
def assign_map_to_match(match_id, map_id, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    if(match is None):
        raise HTTPException(status_code=404, detail="le match n'esxiste pas")     
    map_db = get_map_by_id(db, map_id)
    
    if(map_db is None):
        raise HTTPException(status_code=404, detail="la map n'existe pas")
    
    map_data = map_db.map_data or {}
    layout = map_data.get("layout", [])
    monster_spawns = _monster_spawns_from_layout(layout)

    game_map = GameMap(
        map_id=map_db.map_id,
        name=map_db.name,
        layout=layout,
        tmx_path=map_db.tmx_path,
        monster_spawns=monster_spawns
    )

    assigned_result = match.assign_map(game_map)
    if not assigned_result:
        raise HTTPException(status_code=400, detail="impossible d'assigner la map au match ")
    
    updated_match_db = update_match_map_id(db, match_id, map_id)
    if updated_match_db is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas en base")
    
    return match.match_info()

def _monster_spawns_from_layout(layout):
    """Repère chaque 'M' du layout et en fait une zone d'apparition (type de monstre choisi au hasard)."""
    spawns = []

    for y, row in enumerate(layout):
        for x, tile in enumerate(row):
            if tile == "M":
                spawns.append({"x": x, "y": y, "allowed_types": ["goblin", "orc", "slime"]})

    return spawns