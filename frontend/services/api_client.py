import requests

from frontend.config import API_BASE_URL

class ApiClientError(Exception):
    pass

class ApiClient:
    def __init__(self, base_url=API_BASE_URL):
        self.base_url = base_url
    
    def get(self, path):
        try:
            response = requests.get(f"{self.base_url}{path}")
            return self._handle_response(response)
        except requests.RequestException as error:
            raise ApiClientError("Impossible de contacter le serveur.") from error
    
    def post(self, path, data=None):
        try:
            response = requests.post(f"{self.base_url}{path}", json=data)
            return self._handle_response(response)
        except requests.RequestException as error:
            raise ApiClientError("Impossible de contacter le serveur.") from error
        
    def _handle_response(self, response):
        if response.status_code < 400:
            return response.json()
        
        try:
            error_data = response.json()
            detail = error_data.get("detail", "Erreur inconnue.")
        except ValueError:
            detail = "Erreur inconnue du serveur."
            
        raise ApiClientError(detail)
    
    def register(self, user_id, username, password):
        return self.post("/register", {
            "user_id": user_id,
            "username": username,
            "password": password
        })
    
    def login(self, user_id, password):
        return self.post("/login", {
            "user_id": user_id,
            "password": password
        })
        
    def logout(self, token):
        return self.post("/logout", {
            "token": token
        })
        
    def current_user_state(self, token):
        return self.post("/current_user_state", {
            "token": token
        })
        
    def create_match(self, match_id, token, is_public, max_players, seed):
        return self.post(f"/create_match/{match_id}", {
            "token": token,
            "is_public": is_public,
            "max_players": max_players,
            "seed": seed
        })
        
    def cancel_waiting_match(self, match_id, token):
        return self.post(f"/cancel_waiting_match/{match_id}", {
            "token": token
        })
        
    def list_maps(self):
        return self.get("/list_maps")

    def create_map(self, map_id, name, layout):
        return self.post("/create_map", {
            "map_id": map_id,
            "name": name,
            "layout": layout,
        })
    
    def assign_map_to_match(self, match_id, map_id):
        return self.post(f"/assign_map_to_match/{match_id}/{map_id}", {})
    
    def start_match(self, match_id):
        return self.post(f"/start_match/{match_id}", {})
    
    
    def add_player_to_match(self, match_id, token):
        return self.post(f"/add_player_to_match/{match_id}", {
            "token": token
        })
        
    def leave_waiting_match(self, match_id, token):
        return self.post(f"/leave_waiting_match/{match_id}", {
            "token": token
        })
        
    def move_player(self, match_id, token, direction):
        return self.post(f"/move_player/{match_id}", {
            "token": token,
            "direction": direction
        })
        
    def attack_monsters(self, match_id, token):
        return self.post(f"/attack_monsters/{match_id}", {
            "token": token
        })
        
    def save_match(self, match_id, token):
        return self.post("/save_match", {
            "match_id": match_id,
            "token": token
            })
        
    def quit_match(self, match_id, token):
        return self.post(f"/quit_match/{match_id}", {
            "token": token
        })
        
    def list_saved_matches(self, token):
        return self.post("/list_saved_matches", {
            "token": token
        })
        
    def reload_saved_match(self, match_id, token):
        return self.post(f"/reload_saved_match/{match_id}", {
            "token": token
        })