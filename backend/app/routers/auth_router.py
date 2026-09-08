from backend.app.core.game_server_instance import game_server
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal, get_db
from backend.app.db.repositories import delete_waiting_match_db, create_monster_instance_db, delete_match_player_db, get_monster_instance_db_by_id, list_match_player_dbs_by_match, list_monster_instance_dbs_by_match, list_saved_match_dbs_by_owner, save_monster_instance_state, update_match_end_state, update_match_player_state, update_match_reload_state, update_match_save_state, update_match_start_state, create_user_session, delete_session, get_match_db_by_id, get_match_player_db, get_user_by_id, create_user, get_user_by_token, get_map_by_id, list_game_maps, create_game_map, update_game_map_layout, get_monster_type_by_id, list_monster_type_dbs, create_monster_type_db, create_match_db, create_match_player_db, update_match_map_id, update_monster_instance_state, update_user_score
from backend.app.models.User import User
from backend.app.schemas.user_requests import CreateUserRequest, GetProfilRequest, LoginRequest, LogoutRequest

auth_router = APIRouter()

@auth_router.get("/health")
def get_health():
    return {
        "status": "ok",
        "matches_count": len(game_server.matches_by_id)
        }
    
# AUTHENTIFICATION
    
@auth_router.post("/register")
def register(data:CreateUserRequest, db:Session = Depends(get_db)):
    existing_user = get_user_by_id(db, data.user_id)
    
    if existing_user is not None:
        raise HTTPException(status_code=400, detail="utilisateur déjà existant")
    
    user_db = create_user(db, data.user_id, data.username)
    
    user = User(user_db.user_id, user_db.username)
    game_server.create_user(user)
    
    
    return user.user_info()

@auth_router.post("/login")
def login(data: LoginRequest, db:Session = Depends(get_db)):
    user_db = get_user_by_id(db, data.user_id)
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")
    
    user = User(user_db.user_id, user_db.username)
    user.score = user_db.score

    game_server.create_user(user)

    token = game_server.create_session(user)
    create_user_session(db, token, user.user_id)

    return {
        "message": "Connexion réussie.",
        "token": str(token),
        "user": user.user_info()
    }
    

@auth_router.post("/logout")
def logout(data: LogoutRequest, db: Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")
    
    session_deleted = delete_session(db, data.token)
    if not session_deleted:
        raise HTTPException(status_code=400, detail="la session n'a pas pu être supprimée")
    
    game_server.remove_session(data.token)
    
    return {
        "message": "Déconnexion réussie.",
        "token": str(data.token),
        "user": user_db.user_id
    }
    
@auth_router.post("/profil")
def get_profil(data: GetProfilRequest, db: Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")
    
    return {
        "user_id": user_db.user_id,
        "username": user_db.username,
        "score": user_db.score
    }

@auth_router.post("/current_user_state")
def current_user_state(data: GetProfilRequest, db: Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")

    match = game_server.get_active_match_for_user(user_db.user_id)
    
    return {
        "user": user_db.user_info(),
        "has_active_match": match is not None,
        "active_match": None if match is None else match.match_info()
    }