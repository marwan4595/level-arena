from frontend.services.api_client import ApiClientError


class MatchWaitingRoomController:
    def __init__(self, app, view):
        self.app = app
        self.view = view

    def back_to_public_match(self):
        from frontend.views.public_matches_view import PublicMatchesView
        
        match = self.app.session.active_match or {}
        token = self.app.session.token

        if not match:
            self.view.set_message("Aucune partie active.")
            return

        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            return
        
        match_id = match.get("match_id")

        if not match_id:
            self.view.set_message("Partie invalide.")
            return
        
        try:
            self.app.api_client.leave_waiting_match(match_id, token)
            self.app.session.update_active_match(None)
            public_matches_view = PublicMatchesView(self.app)
            self.app.screen_manager.set_view(public_matches_view)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        

    def cancel_match_owner(self):
        match = self.app.session.active_match or {}
        user = self.app.session.user or {}
        token = self.app.session.token

        if not match:
            self.view.set_message("Aucune partie active.")
            return

        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            return

        if match.get("owner_user_id") != user.get("user_id"):
            self.view.set_message("Vous n'êtes pas l'owner de la partie.")
            return

        if match.get("status") != "waiting":
            self.view.set_message("Seule une partie en attente peut être annulée.")
            return

        try:
            self.app.api_client.cancel_waiting_match(
                match_id=match["match_id"],
                token=token
            )
        except ApiClientError as error:
            self.view.set_message(str(error))
            return

        self.app.session.update_active_match(None)
        self._open_match_config()

    def _open_match_config(self):
        from frontend.views.match_config_view import MatchConfigView

        match_config_view = MatchConfigView(self.app)
        self.app.screen_manager.set_view(match_config_view)
        
    def start_match(self):
        match = self.app.session.active_match
        user = self.app.session.user
        
        if match is None:
            self.view.set_message("Aucun match active")
            return
        if user.get("user_id") != match.get("owner_user_id"):
            self.view.set_message("Vous n'etes pas l'admin de la partie")
            return
        if match.get("game_map") is None:
            self.view.set_message("pas de map assigner")
            return
        
        try:
            match_data = self.app.api_client.start_match(match.get("match_id"))
            self.app.session.update_active_match(match_data)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        self.open_game_view()
        
    def open_game_view(self):
        from frontend.views.game_view import GameView

        game_view = GameView(self.app)
        self.app.screen_manager.set_view(game_view)
    
    def open_list_public_match_view(self):
        from frontend.views.public_matches_view import PublicMatchesView
        
        public_matches_view = PublicMatchesView(self.app)
        self.app.screen_manager.set_view(public_matches_view)
        