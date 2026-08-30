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
        
    def _get_active_match_context(self):
        token = self.app.session.token
        match = self.app.session.active_match

        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            self.app.session.logout()
            self._open_login()
            return None

        if match is None:
            self.view.set_message("Aucune partie active.")
            return None

        match_id = match.get("match_id")

        if not match_id:
            self.view.set_message("Match invalide.")
            return None

        return token, match_id
    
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
        context = self._get_active_match_context()

        if context is None:
            return

        token, match_id = context
        
        try:
            self.app.api_client.move_player(match_id, token, direction)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
    def attack_monsters(self):
        context = self._get_active_match_context()

        if context is None:
            return

        token, match_id = context

        user = self.app.session.user or {}
        self.view.trigger_local_attack(user.get("user_id")) # feedback visuel immédiat, avant la réponse du serveur

        try:
            self.app.api_client.attack_monsters(match_id, token)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
    def save_game(self):
        context = self._get_active_match_context()

        if context is None:
            return

        token, match_id = context

        try:
            self.app.api_client.save_match(match_id, token)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        self.view.set_message("Partie sauvegardée.")
        self.view.is_game_menu_open = False
        
        
    def end_game(self):
        context = self._get_active_match_context()

        if context is None:
            return

        token, match_id = context

        try:
            self.app.api_client.quit_match(match_id, token)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        self.app.session.update_active_match(None)
        self._open_main_menu()
        
    def leave_result_screen(self):
        self.app.session.update_active_match(None)
        self._open_main_menu()
    
    def _open_main_menu(self):
        from frontend.views.main_menu_view import MainMenuView

        main_menu_view = MainMenuView(self.app)
        self.app.screen_manager.set_view(main_menu_view)
        
        
    def _open_login(self):
        from frontend.views.login_view import LoginView

        login_view = LoginView(self.app)
        self.app.screen_manager.set_view(login_view)
        
    def send_chat_message(self):
        message = self.view.message_input.text.strip()
        if message == "":
            return    
            
        self.app.realtime_client.send_chat_message(message)
        self.view.message_input.text = ""
        
    def chat_messages(self):
        return self.app.realtime_client.chat_messages[-6:]