import socketio
from frontend.config import API_BASE_URL

class RealTimeClient:
    def __init__(self, app):
        self.app = app
        self.sio = socketio.Client(reconnection=True) #cree le client socket.io pygame
        self.connected = False
        
        self.public_matches = []
        
        self.sio.on("connect", self._on_connect) #quand le server accepte la connection appelle _on_connect
        self.sio.on("disconnect", self._on_disconnect)
        self.sio.on("public_matches_state", self._on_public_matches_state)
        
        
        
    def connect(self):
        if self.connected:
            return
        
        self.sio.connect(API_BASE_URL)
    
    def disconnect(self):
        if self.connected:
            self.sio.disconnect()

    def _on_connect(self):
        self.connected = True
        print("Socket.IO connecté côté frontend.")

    def _on_disconnect(self):
        self.connected = False
        print("Socket.IO déconnecté côté frontend.")
        
    def _on_public_matches_state(self, matches):
        print("public_matches_state reçu : ", matches)
        self.public_matches = matches
        
    def join_public_matches(self):
        if not self.connected:
            self.connect()
            
        token = self.app.session.token
        
        if token is None:
            print("pas de token")
            return
        
        self.sio.emit("join_public_matches", {"token": token})
        
    