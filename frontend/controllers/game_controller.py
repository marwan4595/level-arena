import pygame

from frontend.services.api_client import ApiClientError


class GameController:
    def __init__(
        self,
        app,
        view
    ):
        self.app = app
        self.view = view
    
    def handle_key(self, key):
        if key == pygame.K_z:
            self.move_player("up")
            return
        if key == pygame.K_s:
            self.move_player("down")
            return
        if key == pygame.K_q:
            self.move_player("left")
            return
        if key == pygame.K_d:
            self.move_player("right")
            return
        if key == pygame.K_SPACE:
            self.attack_monsters()
            return
        
    def handle_mouse_button(self, button, position):
        if button == 1:
            #developper la logique des attacks
            return
    
    def move_player(self, direction):
        token = self.app.session.token
        match = self.app.session.active_match
        
        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            self.app.session.logout()
            self._open_login()
            return
        
        if match is None:
            self.view.set_message("Aucune partie active.")
            return
        
        match_id = match.get("match_id")
        
        if not match_id:
            self.view.set_message("Match invalide.")
            return
        
        try:
            self.app.api_client.move_player(match_id, token, direction)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
    def attack_monsters(self):
        token = self.app.session.token
        match = self.app.session.active_match

        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            self.app.session.logout()
            self._open_login()
            return

        if match is None:
            self.view.set_message("Aucune partie active.")
            return

        match_id = match.get("match_id")

        if not match_id:
            self.view.set_message("Match invalide.")
            return

        try:
            self.app.api_client.attack_monsters(match_id, token)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        
        
    def _open_login(self):
        from frontend.views.login_view import LoginView

        login_view = LoginView(self.app)
        self.app.screen_manager.set_view(login_view)