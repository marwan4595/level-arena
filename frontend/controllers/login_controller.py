from frontend.services.api_client import ApiClientError


class LoginController:
    def __init__(
        self,
        app,
        view
    ):
        self.app = app
        self.view = view
        
    def login(self):
        
        user_id = self.view.user_id_input.text.strip()
        if user_id == "":
            self.view.set_message("User ID manquant")
            return 
        
        password = self.view.password_input.text.strip()
        if  password == "":
            self.view.set_message("Password manquant")
            return 
            
        try:
            data = self.app.api_client.login(user_id, password)
            self._finish_authentification(data)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        
    def register(self):
        user_id = self.view.user_id_input.text.strip()
        username = self.view.username_input.text.strip()
        password = self.view.password_input.text.strip()
        
        if user_id == "":
            self.view.set_message("User ID manquant")
            return
        
        if username == "":
            self.view.set_message("User name manquant")
            return
        
        if  password == "":
            self.view.set_message("Password manquant")
            return 
        
        try:
            self.app.api_client.register(user_id, username, password)
            data_login = self.app.api_client.login(user_id, password)
            self._finish_authentification(data_login)
        except ApiClientError as error:
            self.view.set_message(str(error))
            return
        
        
    def _finish_authentification(self, data):
        token = data["token"]
        user = data["user"]
        
        self.app.session.login(token, user)
        
        current_state = self.app.api_client.current_user_state(token)
        
        self.app.session.login(token, current_state["user"])
        self.app.session.update_active_match(current_state["active_match"])
        
        self._open_main_menu()
    
    def _open_main_menu(self):
        from frontend.views.main_menu_view import MainMenuView
        
        main_menu_view = MainMenuView(self.app)
        self.app.screen_manager.set_view(main_menu_view)

        
        
        