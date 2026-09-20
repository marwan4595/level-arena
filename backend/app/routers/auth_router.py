from backend.app.core.game_server_instance import game_server
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.app.db.database import get_db
from backend.app.db.repositories import get_user_by_id, create_user, create_user_session, get_user_by_token, delete_session
from backend.app.models.User import User
from backend.app.schemas.user_requests import CreateUserRequest, GetProfilRequest, LoginRequest, LogoutRequest
import bcrypt

auth_router = APIRouter()

@auth_router.get("/health")
def get_health():
    """Verifie que le serveur tourne (utilise pour le deploiement)."""
    return {
        "status": "ok",
        "matches_count": len(game_server.matches_by_id)
        }

# AUTHENTIFICATION

@auth_router.post("/register")
def register(data:CreateUserRequest, db:Session = Depends(get_db)):
    """Cree un nouvel utilisateur (compte, pas encore connecte)."""
    existing_user = get_user_by_id(db, data.user_id)

    if existing_user is not None:
        raise HTTPException(status_code=400, detail="utilisateur déjà existant")
    
    password_hash = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()

    user_db = create_user(db, data.user_id, data.username, password_hash)

    user = User(user_db.user_id, user_db.username)
    game_server.create_user(user)


    return user.user_info()

@auth_router.post("/login")
def login(data: LoginRequest, db:Session = Depends(get_db)):
    """Ouvre une session (token) pour un utilisateur existant."""
    user_db = get_user_by_id(db, data.user_id)
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")
    
    if not bcrypt.checkpw(data.password.encode(), user_db.password_hash.encode()):
        raise HTTPException(status_code=401, detail="mot de passe incorrect")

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
    """Ferme la session d'un utilisateur (token invalide apres coup)."""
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
    """Infos de profil de l'utilisateur connecte (id, nom, score)."""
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
    """Etat courant de l'utilisateur : profil, et match actif s'il y en a un (utile au retour sur l'app)."""
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")

    match = game_server.get_active_match_for_user(user_db.user_id)

    return {
        "user": user_db.user_info(),
        "has_active_match": match is not None,
        "active_match": None if match is None else match.match_info()
    }
