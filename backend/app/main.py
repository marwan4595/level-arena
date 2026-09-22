import asyncio

from fastapi import FastAPI
from backend.app.db.database import SessionLocal, Base, engine
from backend.app.core.game_server_instance import game_server
from backend.app.core.match_helpers import sync_ended_match_to_db
import socketio
from backend.app.realtime.socket_server import sio, init_realtime, emit_match_state

from backend.app.routers.map_router import map_router
from backend.app.routers.auth_router import auth_router
from backend.app.routers.match_router import match_router
from backend.app.routers.monster_router import monster_router
from backend.app.routers.admin_router import admin_router

app = FastAPI()

# aucune route ici, juste l'assemblage des routeurs par domaine
app.include_router(map_router)
app.include_router(auth_router)
app.include_router(match_router)
app.include_router(monster_router)
app.include_router(admin_router)

Base.metadata.create_all(bind=engine) # cree les tables manquantes au demarrage

init_realtime(game_server) # branche socket.io sur game_server

async def monster_tick_loop():
    """tourne en fond, tick les monstres toutes les 1.5s et sync les matchs finis en base"""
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
    monster_tick_task = asyncio.create_task(monster_tick_loop()) # lance la boucle au demarrage

@app.on_event("shutdown")
async def stop_monster_tick_loop():
    global monster_tick_task # pour pas qu'elle tourne dans le vide apres extinction

    if monster_tick_task is not None:
        monster_tick_task.cancel()
    
    try:
        await monster_tick_task
    except asyncio.CancelledError:
        pass
    
    monster_tick_task = None
    


# cree une app qui dit si c'est une requete socket.io -> je la donne à socket.io si non à FastAPI
socket_app = socketio.ASGIApp(sio, other_asgi_app=app) 
    


    