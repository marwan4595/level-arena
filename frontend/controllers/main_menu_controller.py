from frontend.services.api_client import ApiClientError


class MainMenuController:
    def __init__(
        self,
        app,
        view
    ):
        self.app = app
        self.view = view
        
    def logout(self):
        token = self.app.session.token
        
        if not token:
            self.app.session.logout()
            self._open_login()
            return
        
        try:
            self.app.api_client.logout(token)
            self.app.session.logout()
            self._open_login()
        except ApiClientError as error:
            self.view.set_message(str(error))
    
    def _open_login(self):
        from frontend.views.login_view import LoginView
        
        login_view = LoginView(self.app)
        self.app.screen_manager.set_view(login_view)
        
    def open_match_config(self):
        from frontend.views.match_config_view import MatchConfigView
        
        match_config_view = MatchConfigView(self.app)
        self.app.screen_manager.set_view(match_config_view)
        
    def open_public_matches(self):
        from frontend.views.public_matches_view import PublicMatchesView
        
        public_matches_view = PublicMatchesView(self.app)
        self.app.screen_manager.set_view(public_matches_view)
    
    def open_saved_matches(self):
        from frontend.views.saved_matches_view import SavedMatchesView

        saved_matches_view = SavedMatchesView(self.app)
        self.app.screen_manager.set_view(saved_matches_view)

    def open_map_editor_config(self):
        from frontend.views.map_editor_view import MapEditeurView

        map_editor_config_view = MapEditeurView(self.app)
        self.app.screen_manager.set_view(map_editor_config_view)
