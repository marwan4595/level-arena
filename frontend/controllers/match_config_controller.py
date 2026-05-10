from uuid import uuid4

from frontend.services.api_client import ApiClientError


class MatchConfigController:
    def __init__(self, app, view):
        self.app = app
        self.view = view

    def create_match(self):
        token = self.app.session.token

        if not token:
            self.view.set_message("Session expirée. Reconnecte-toi.")
            self.app.session.logout()
            self._open_login()
            return

        max_players_text = self.view.max_player_input.text.strip()
        seed_text = self.view.seed_input.text.strip()
        is_public = self.view.is_public_input.value

        if max_players_text == "":
            self.view.set_message("Nombre de joueurs manquant.")
            return

        try:
            max_players = int(max_players_text)
        except ValueError:
            self.view.set_message("Le nombre de joueurs doit être un nombre.")
            return

        if max_players < 1 or max_players > 2:
            self.view.set_message("Nombre de joueurs : 1 à 2 maximum.")
            return

        seed = None

        if seed_text != "":
            try:
                seed = int(seed_text)
            except ValueError:
                self.view.set_message("La seed doit être un nombre.")
                return

        match_id = "match_" + uuid4().hex[:8]

        try:
            match_data = self.app.api_client.create_match(
                match_id=match_id,
                token=token,
                is_public=is_public,
                max_players=max_players,
                seed=seed
            )
        except ApiClientError as error:
            self.view.set_message(str(error))
            return

        self.app.session.update_active_match(match_data)
        self._open_waiting_room()

    def back_to_main_menu(self):
        from frontend.views.main_menu_view import MainMenuView

        main_menu_view = MainMenuView(self.app)
        self.app.screen_manager.set_view(main_menu_view)

    def _open_login(self):
        from frontend.views.login_view import LoginView

        login_view = LoginView(self.app)
        self.app.screen_manager.set_view(login_view)

    def _open_waiting_room(self):
        from frontend.views.match_waiting_room_view import MatchWaitingRoomView

        match_waiting_room_view = MatchWaitingRoomView(self.app)
        self.app.screen_manager.set_view(match_waiting_room_view)