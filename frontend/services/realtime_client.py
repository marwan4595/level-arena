import socketio
from frontend.config import API_BASE_URL

class RealTimeClient:
    def __init__(self, app):
        self.app = app
        self.sio = socketio.Client(reconnection=True) #cree le client socket.io pygame
        self.connected = False
        
        self.sio.on("connect", self._on_connect) #quand le server accepte la connection appelle _on_connect
        self.sio.on("disconnect", self._on_disconnect)
        
    def connect(self):
        if self.connected:
            return
        
        self.sio.connected(API_BASE_URL)
    
    def disconnect(self):
        if self.connected:
            self.sio.disconnect()

    def _on_connect(self):
        self.connected = True
        print("Socket.IO connecté côté frontend.")

    def _on_disconnect(self):
        self.connected = False
        print("Socket.IO déconnecté côté frontend.")