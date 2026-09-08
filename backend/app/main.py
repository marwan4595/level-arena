import asyncio

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal, get_db
from backend.app.db.repositories import delete_waiting_match_db, create_monster_instance_db, delete_match_player_db, get_monster_instance_db_by_id, list_match_player_dbs_by_match, list_monster_instance_dbs_by_match, list_saved_match_dbs_by_owner, save_monster_instance_state, update_match_end_state, update_match_player_state, update_match_reload_state, update_match_save_state, update_match_start_state, create_user_session, delete_session, get_match_db_by_id, get_match_player_db, get_user_by_id, create_user, get_user_by_token, get_map_by_id, list_game_maps, create_game_map, update_game_map_layout, get_monster_type_by_id, list_monster_type_dbs, create_monster_type_db, create_match_db, create_match_player_db, update_match_map_id, update_monster_instance_state, update_user_score
from backend.app.core.game_server_instance import game_server
from backend.app.models.User import User
from backend.app.models.map import GameMap
from backend.app.models.MatchPlayer import MatchPlayer
from backend.app.models.match import Match
from backend.app.models.monster_instance import MonsterInstance
from backend.app.models.monster_state import MonsterState
from backend.app.models.monster_type import MonsterType
from backend.app.schemas.map_requests import CreateMapRequest
from backend.app.schemas.match_requests import CreateMatchRequest, SaveMatchRequest
from backend.app.schemas.monster_requests import CreateMonsterTypeRequest, DamageMonsterRequest, SpawnMonsterInstanceRequest
from backend.app.schemas.player_requests import AddPlayerToMatchRequest, DamagePlayerRequest, MovePlayerRequest, PlayerQuitMatchRequest
from backend.app.schemas.user_requests import CreateUserRequest, GetProfilRequest, LoginRequest, LogoutRequest
from backend.app.db.database import Base, engine
import socketio
from backend.app.realtime.socket_server import sio, init_realtime, emit_public_matches_state, emit_match_state, emit_match_cancelled

from backend.app.routers.map_router import map_router
from backend.app.routers.auth_router import auth_router
from backend.app.routers.match_router import match_router
from backend.app.routers.monster_router import monster_router
from backend.app.routers.admin_router import admin_router
from backend.app.core.match_helpers import sync_ended_match_to_db, save_match_snapshot_to_db, monster_spawns_from_layout

app = FastAPI()

app.include_router(map_router)
app.include_router(auth_router)
app.include_router(match_router)
app.include_router(monster_router)
app.include_router(admin_router)

Base.metadata.create_all(bind=engine)

init_realtime(game_server)

async def monster_tick_loop():
    try:
        while True:
            await asyncio.sleep(1.5)
            
            db = SessionLocal()
            
            try:
                update_matches = game_server.update_started_matches_monsters()
                
                for match in update_matches:
                    if match.status == "ended":
                        sync_ended_match_to_db(db, match)
                    
                    await emit_match_state(match.match_id)
            
            finally:
                db.close()
    except asyncio.CancelledError:
        pass
            

monster_tick_task = None

@app.on_event("startup")
async def start_monster_tick_loop():
    global monster_tick_task
    monster_tick_task = asyncio.create_task(monster_tick_loop())
    
@app.on_event("shutdown")
async def stop_monster_tick_loop():
    global monster_tick_task
    
    if monster_tick_task is not None:
        monster_tick_task.cancel()
    
    try:
        await monster_tick_task
    except asyncio.CancelledError:
        pass
    
    monster_tick_task = None
    


# cree une app qui dit si c'est une requete socket.io -> je la donne à socket.io si non à FastAPI
socket_app = socketio.ASGIApp(sio, other_asgi_app=app) 
    


    