



from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.core.game_server_instance import game_server
from backend.app.core.match_helpers import sync_ended_match_to_db
from backend.app.db.database import get_db
from backend.app.db.repositories import create_monster_instance_db, create_monster_type_db, get_monster_instance_db_by_id, get_monster_type_by_id, get_user_by_token, list_monster_type_dbs
from backend.app.models.monster_instance import MonsterInstance
from backend.app.models.monster_type import MonsterType
from backend.app.realtime.socket_server import emit_match_state
from backend.app.schemas.monster_requests import CreateMonsterTypeRequest, SpawnMonsterInstanceRequest
from backend.app.schemas.user_requests import GetProfilRequest


monster_router = APIRouter()

@monster_router.post("/create_monster_type")
def create_monster_type(data:CreateMonsterTypeRequest, db:Session = Depends(get_db)):
    existing_monster_type = get_monster_type_by_id(db, data.monster_type_id)
    if existing_monster_type is not None :
        raise HTTPException(status_code=400, detail="Ce type de monstre existe déjà.")
    
    monster_type = create_monster_type_db(
        db,
        data.monster_type_id,
        data.name,
        data.base_hp,
        data.base_damage,
        data.speed,
        data.score_value
    )
    
    return monster_type.monster_type_info()

@monster_router.get("/list_monster_types")
def list_monster_types(db:Session = Depends(get_db)):
    monster_types = list_monster_type_dbs(db)
    
    return [monster_type.monster_type_info() for monster_type in monster_types]


@monster_router.post("/spawn_monster_in_match/{match_id}/{monster_type_id}")
def spawn_monster_in_match(data:SpawnMonsterInstanceRequest, match_id, monster_type_id, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    monster_type_db = get_monster_type_by_id(db, monster_type_id)
    if monster_type_db is None:
        raise HTTPException(status_code=404, detail="le type de monstre n'existe pas")
    
    monster_type = MonsterType(
        monster_type_id=monster_type_db.monster_type_id,
        name=monster_type_db.name,
        base_hp=monster_type_db.base_hp,
        base_damage=monster_type_db.base_damage,
        speed=monster_type_db.speed,
        score_value=monster_type_db.score_value
    )
    
    existing_monster_instance = get_monster_instance_db_by_id(db, data.monster_instance_id)
    if existing_monster_instance is not None:
        raise HTTPException(status_code=400, detail="cette instance de monstre existe déjà")
    
    monster_instance = MonsterInstance(
        data.monster_instance_id,
        monster_type,
        data.x,
        data.y,
        data.current_state
    )
    result = match.add_monster_instance(monster_instance)
    if not result:
        raise HTTPException(status_code=400, detail="l'instance du monstre n'a pas pu être créée")
    
    monster_instance_db = create_monster_instance_db(
        db,
        monster_instance_id=monster_instance.monster_instance_id,
        match_id=match.match_id,
        monster_type_id=monster_instance.monster_type.monster_type_id,
        x=monster_instance.x,
        y=monster_instance.y,
        current_hp=monster_instance.current_hp,
        current_state=monster_instance.current_state.value
    )
    if monster_instance_db is None:
        raise HTTPException(status_code=400, detail="l'instance du monstre n'a pas pu être créée en db")
    
    return match.match_info()

@monster_router.post("/attack_monsters/{match_id}")
async def attack_monsters(match_id, data:GetProfilRequest, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    
    if match is None:
        raise HTTPException(status_code=404, detail="Le match n'existe pas.")
    
    user_db = get_user_by_token(db, data.token)
    
    if user_db is None:
        raise HTTPException(status_code=404, detail="L'utilisateur n'existe pas.")
    
    active_match = game_server.get_active_match_for_user(user_db.user_id)

    if active_match is None or active_match.match_id != match_id:
        raise HTTPException(status_code=400, detail="Ce match n'est pas le match actif du joueur.")
    
    if match.status != "started":
        raise HTTPException(status_code=400, detail="La partie n'est pas démarrée.")
    
    attack_complete = match.attack_monsters_around_player(user_db.user_id)
    
    if not attack_complete:
        raise HTTPException(status_code=400, detail="l'attaque n'a pas pue être executer")
    
    if match.status == "ended":
        sync_ended_match_to_db(db, match)
            
    await emit_match_state(match_id)
    
    return match.match_info()


@monster_router.post("/update_monsters/{match_id}")
def update_monsters(match_id, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    updated_monsters = match.update_monsters()
    if not updated_monsters:
        raise HTTPException(status_code=400, detail="les monstres n'ont pas pu être mis à jour")
    
    if match.status == "ended":
        sync_ended_match_to_db(db, match)
    
    return match.match_info()