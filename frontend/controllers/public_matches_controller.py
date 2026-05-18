
from frontend.services.api_client import ApiClientError


class PublicMatchesController:
    def __init__(
        self,
        app,
        view
    ):
        self.app = app
        self.view = view
        
    def _open_waiting_match_room(self):
        from frontend.views.match_waiting_room_view import MatchWaitingRoomView

        match_waiting_room_view = MatchWaitingRoomView(self.app)
        self.app.screen_manager.set_view(match_waiting_room_view)
        
    def join_match(self, match):
        token = self.app.session.token
        
        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            self.app.session.logout()
            self._open_login()
            return
        
        match_id = match.get("match_id")
        
        try:
            match_data = self.app.api_client.add_player_to_match(match_id, token)
            self.app.session.update_active_match(match_data)
            self._open_waiting_match_room()
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
    def join_public_matches(self):
        self.app.realtime_client.join_public_matches()
    
    def update_list_of_available_matches(self):
        self.view.matches = self.app.realtime_client.public_matches
        
        if not self.view.matches:
            self.view.set_message("Aucune partie publique disponible.")
        else:
            self.view.set_message("")
            
    def _open_login(self):
        from frontend.views.login_view import LoginView

        login_view = LoginView(self.app)
        self.app.screen_manager.set_view(login_view)
        
    def back_to_main_menu(self):
        from frontend.views.main_menu_view import MainMenuView

        main_menu_view = MainMenuView(self.app)
        self.app.screen_manager.set_view(main_menu_view)