import socketio
from frontend.config import API_BASE_URL

class RealTimeClient:
    def __init__(self, app):
        self.app = app
        self.sio = socketio.Client(reconnection=True) #cree le client socket.io pygame
        self.connected = False
        
        self.public_matches = []
        self.match_cancelled = False
        self.match_cancelled_message = None
        self.chat_messages = []
        
        self.sio.on("connect", self._on_connect) #quand le server accepte la connection appelle _on_connect
        self.sio.on("disconnect", self._on_disconnect)
        self.sio.on("public_matches_state", self._on_public_matches_state)
        self.sio.on("match_state", self._on_match_state)
        self.sio.on("match_cancelled", self._on_match_cancelled)
        self.sio.on("chat_message", self._on_chat_message)
        
        
        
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
        
    def _on_match_state(self, match):
        print("match_state reçu : ", match)
        self.app.session.update_active_match(match)
        
    def join_match(self):
        if not self.connected:
            self.connect()
            
        token = self.app.session.token
        active_match = self.app.session.active_match

        if active_match is None:
            print("pas de match actif")
            return

        match_id = active_match.get("match_id")
        
        if token is None:
            print("pas de token")
            return
        
        data = {
            "token": token,
            "match_id": match_id
        }
        self.match_cancelled = False
        self.match_cancelled_message = None
        
        self.sio.emit("join_match", data)
        
    def _on_match_cancelled(self, data):
        print("match_cancelled reçu : ", data)

        active_match = self.app.session.active_match

        if active_match is None:
            return

        cancelled_match_id = data.get("match_id")
        active_match_id = active_match.get("match_id")

        if cancelled_match_id != active_match_id:
            return

        self.app.session.update_active_match(None)
        self.match_cancelled = True
        self.match_cancelled_message = data.get("message", "La partie a été annulée.")
        
    
    def send_chat_message(self, text):
            if not self.connected:
                self.connect()
                
            token = self.app.session.token
            active_match = self.app.session.active_match
    
            if active_match is None:
                print("pas de match actif")
                return
    
            match_id = active_match.get("match_id")
            
            if token is None:
                print("pas de token")
                return
            
            if text == "":
                print("pas de message")
                return
            
            data = {
                "token": token,
                "match_id": match_id,
                "message": text
            }
            
            self.sio.emit("send_chat_message", data)
            
    def _on_chat_message(self, data):

        active_match = self.app.session.active_match

        if active_match is None:
            return
        
        self.chat_messages.append(data)   
        
    