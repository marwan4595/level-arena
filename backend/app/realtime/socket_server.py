import socketio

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