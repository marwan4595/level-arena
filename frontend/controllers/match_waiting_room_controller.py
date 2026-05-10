from frontend.services.api_client import ApiClientError


class MatchWaitingRoomController:
    def __init__(self, app, view):
        self.app = app
        self.view = view

    def start_match(self):
        self.view.set_message("Le démarrage de la partie sera branché après la sélection de map.")

    def back_to_list_match_public(self):
        self.view.set_message("La liste des parties publiques sera ajoutée plus tard.")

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