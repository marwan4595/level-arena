import socketio

# cree le server Socket.io
sio = socketio.AsyncServer(
    async_mode="asgi", #l'utiliser dans une app ASGI (compatible avec FastAPI)
    cors_allowed_origins="*" #autorise les connexions depuis le frontend en local
)

@sio.event # fonction appeler automatiquement quand un client se connecte
async def connect(sid, environ, auth): # sid est l'identifiant de connexion du client
    print(f"Client Socket.IO connecté : {sid}")
    
@sio.event # fonction appeler automatiquement quand un client se deconnecte
async def disconnect(sid):
    print(f"Client Socket.IO déconnecté : {sid}")
    