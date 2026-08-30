import socketio

from backend.app.db.database import SessionLocal
from backend.app.db.repositories import get_user_by_token

# cree le server Socket.io
sio = socketio.AsyncServer(
    async_mode="asgi", #l'utiliser dans une app ASGI (compatible avec FastAPI)
    cors_allowed_origins="*" #autorise les connexions depuis le frontend en local
)

_game_server = None

def init_realtime(game_server):
    global _game_server
    _game_server = game_server


@sio.event # fonction appeler automatiquement quand un client se connecte
async def connect(sid, environ, auth): # sid est l'identifiant unique d'une session socket du client (session id)
    print(f"Client Socket.IO connecté : {sid}")
    
@sio.event # fonction appeler automatiquement quand un client se deconnecte
async def disconnect(sid):
    print(f"Client Socket.IO déconnecté : {sid}")
    
    
@sio.event
async def join_public_matches(sid, data):
    if _game_server is None:
        await sio.emit(
            "error_message",
            {"message": "Serveur temps réel non initialisé."},
            to=sid
        )
        return
    await sio.enter_room(sid, "public_matches")
    
    matches = _game_server.list_public_waiting_matches()
    
    await sio.emit(
        "public_matches_state",
        matches,
        to=sid
    ) 
    
@sio.event
async def emit_public_matches_state():
    if _game_server is None:
        return
    
    matches = _game_server.list_public_waiting_matches()
    
    await sio.emit(
        "public_matches_state",
        matches,
        room="public_matches"
    )
    
@sio.event
async def join_match(sid, data):
    if _game_server is None:
        await sio.emit(
            "error_message",
            {"message": "Serveur temps réel non initialisé."},
            to=sid
        )
        return
    token = data.get("token")
    match_id = data.get("match_id")
    
    if token is None or match_id is None:
        await sio.emit(
            "error_message",
            {"message": "Token ou identifiant de match manquant."},
            to=sid
        )
        return
    
    db = SessionLocal()
    
    try:
        user = get_user_by_token(db, token)
    finally:
        db.close()
        
    if user is None:
        await sio.emit(
            "error_message",
            {"message": "Utilisateur non authentifié."},
            to=sid
        )
        return
    
    match = _game_server.get_match(match_id)
    
    if match is None:
        await sio.emit(
            "error_message",
            {"message": "Partie introuvable."},
            to=sid
        )
        return
    
    active_match = _game_server.get_active_match_for_user(user.user_id)
    
    if active_match is None or active_match.match_id != match_id :
        await sio.emit(
            "error_message",
            {"message": "Vous ne participez pas à cette partie."},
            to=sid
        )
        return
    
    await sio.enter_room(sid, f"match:{match_id}")
    
    await sio.emit(
        "match_state",
        match.match_info(),
        to=sid
    )
    
@sio.event
async def emit_match_state(match_id):
    if _game_server is None:
        return
    
    match = _game_server.get_match(match_id)
    
    if match is None:
        return
    
    await sio.emit(
        "match_state",
        match.match_info(),
        room=f"match:{match_id}"
    )
    
async def emit_match_cancelled(match_id):
    print(f"Emission match_cancelled pour le match {match_id}")
    await sio.emit(
        "match_cancelled",
        {
            "match_id": match_id,
            "message": "La partie a été annulée par l'hôte."
        },
        room=f"match:{match_id}"
    )

@sio.event
async def send_chat_message(sid, data):
    if _game_server is None:
        await sio.emit(
            "error_message",
            {"message": "Serveur temps réel non initialisé."},
            to=sid
        )
        return
    token = data.get("token")
    match_id = data.get("match_id")
    
    if token is None or match_id is None:
        await sio.emit(
            "error_message",
            {"message": "Token ou identifiant de match manquant."},
            to=sid
        )
        return
    
    db = SessionLocal()
    
    try:
        user = get_user_by_token(db, token)
    finally:
        db.close()
        
    if user is None:
        await sio.emit(
            "error_message",
            {"message": "Utilisateur non authentifié."},
            to=sid
        )
        return
    
    match = _game_server.get_match(match_id)
    
    if match is None:
        await sio.emit(
            "error_message",
            {"message": "Partie introuvable."},
            to=sid
        )
        return
    
    active_match = _game_server.get_active_match_for_user(user.user_id)
    
    if active_match is None or active_match.match_id != match_id :
        await sio.emit(
            "error_message",
            {"message": "Vous ne participez pas à cette partie."},
            to=sid
        )
        return
    
    message = data.get("message", "")
    
    if message == "":
        await sio.emit(
            "error_message",
            {"message": "pas de message"},
            to=sid
        )
        return
    
    await sio.emit(
        "chat_message",
        {
            "player_id": user.user_id,
            "match_id": match_id,
            "message": message
        },
        room=f"match:{match_id}"        
    )