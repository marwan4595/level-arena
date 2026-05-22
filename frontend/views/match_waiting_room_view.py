import pygame
from frontend.config import WINDOW_WIDTH
from frontend.ui.button import Button
from frontend.views.base_view import BaseView
from frontend.controllers.match_waiting_room_controller import MatchWaitingRoomController


class MatchWaitingRoomView(BaseView):
    def __init__(self, app):
        super().__init__(app)

        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 26)

        self.message = ""

        self.back_button = Button(
            x=WINDOW_WIDTH // 2 - 120,
            y=560,
            width=240,
            height=50,
            text="Quitter la salle",
            font=self.font_normal
        )
        self.cancel_button = Button(
            x=WINDOW_WIDTH // 2 - 130,
            y=560,
            width=260,
            height=50,
            text="Annuler la partie",
            font=self.font_normal
        )

        self.start_button = Button(
            x=WINDOW_WIDTH // 2 - 130,
            y=490,
            width=260,
            height=50,
            text="Démarrer la partie",
            font=self.font_normal
        )
        self.controller = MatchWaitingRoomController(app, self)
        
        self.app.realtime_client.join_match()
        self.has_opened_game_view = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            match = self.app.session.active_match or {}
            user = self.app.session.user or {}

            is_owner = user.get("user_id") == match.get("owner_user_id")

            if is_owner and self.start_button.is_clicked(event.pos):
                self.controller.start_match()
                return

            if is_owner and self.cancel_button.is_clicked(event.pos):
                self.controller.cancel_match_owner()
                return
            
            if self.back_button.is_clicked(event.pos):
                self.controller.back_to_public_match()
                return

    def update(self, dt):
        if self.app.realtime_client.match_cancelled:
            self.app.realtime_client.match_cancelled = False
            self.controller.open_list_public_match_view()
            return
        
        self.match = self.app.session.active_match
        
        if self.match is None:
            return
        
        if self.match.get("status") == "started" and not self.has_opened_game_view:
            self.has_opened_game_view = True
            self.controller.open_game_view()

    def draw(self, surface):
        match = self.app.session.active_match or {}
        user = self.app.session.user or {}

        is_owner = user.get("user_id") == match.get("owner_user_id")

        title_surface = self.font_title.render("Salle d'attente", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 90))
        surface.blit(title_surface, title_rect)

        match_id = match.get("match_id", "inconnu")
        status = match.get("status", "inconnu")
        max_players = match.get("max_players", "?")
        players = match.get("players", [])
        players_count = match.get("players_count", len(players))
        game_map = match.get("game_map")
        map_name = "Aucune map" if game_map is None else game_map.get("name", "Map inconnue")

        self._draw_text(surface, f"ID de la partie : {match_id}", 220)
        self._draw_text(surface, f"Statut : {status}", 260)
        self._draw_text(surface, f"Joueurs : {players_count}/{max_players}", 300)
        self._draw_text(surface, f"Map : {map_name}", 340)

        self._draw_text(surface, "Joueurs présents :", 400)

        for index, player in enumerate(players): #sert à avoir le joueur actuel + son numero dans la liste
            player_id = player.get("player_id", "?")
            score = player.get("player_score", 0)

            player_text = f"- ({player_id}) | score : {score}"
            self._draw_text(surface, player_text, 435 + index * 30, font=self.font_small)

        if is_owner:
            self.start_button.draw(surface)
            self.cancel_button.draw(surface)
        else:
            self._draw_text(surface, "En attente que l'admin démarre la partie.", 500)
            self.back_button.draw(surface)

        if self.message:
            message_surface = self.font_small.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 640))
            surface.blit(message_surface, message_rect)

    def _draw_text(self, surface, text, y, font=None):
        if font is None:
            font = self.font_normal

        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text_surface, text_rect)

    def set_message(self, message):
        self.message = message