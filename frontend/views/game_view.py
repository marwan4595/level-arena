from frontend.config import WINDOW_WIDTH
from frontend.controllers.game_controller import GameController
from frontend.ui.button import Button
from frontend.views.base_view import BaseView
from frontend.rendering.map_renderer import MapRenderer
import pygame

class GameView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 26)
        
        match = self.app.session.active_match or {}
        game_map = match.get("game_map") or {}
        layout = game_map.get("layout", [])
        
        self.map_renderer = MapRenderer(layout=layout)
        
        self.is_game_menu_open = False
        self.is_result_overlay_open = False
        
        self.resume_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=250,
            width=200,
            height=50,
            text="Reprendre",
            font=self.font_normal
        )
        self.save_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=320,
            width=200,
            height=50,
            text="Sauvegarder",
            font=self.font_normal
        )
        self.quit_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=390,
            width=200,
            height=50,
            text="Quitter",
            font=self.font_normal
        )
        self.result_quit_button = Button(
            x=WINDOW_WIDTH // 2 - 100,
            y=500,
            width=200,
            height=50,
            text="Quitter",
            font=self.font_normal
        )
        
        self.message = ""
        self.controller = GameController(self.app, self)
    
    def handle_event(self, event):
        if self.is_result_overlay_open:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.result_quit_button.is_clicked(event.pos):
                    self.controller.leave_result_screen()
                    return
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.is_game_menu_open = not self.is_game_menu_open
                return
            if not self.is_game_menu_open:
                self.controller.handle_key(event.key)
                return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_game_menu_open:
                if self.resume_button.is_clicked(event.pos):
                    self.is_game_menu_open = False
                    return
                
                if self.save_button.is_clicked(event.pos):
                    self.controller.save_game()
                    return
                
                if self.quit_button.is_clicked(event.pos):
                    self.controller.end_game()
                    return
    
    def update(self, dt):
        match = self.app.session.active_match or {}
        
        if match.get("status") == "ended":
            self.is_result_overlay_open = True
            self.is_game_menu_open = False
    
    def draw(self, surface):
        title_surface = self.font_title.render("Partie démarrée !", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 90))
        surface.blit(title_surface, title_rect)
        
        match = self.app.session.active_match or {}
        match_id = match.get("match_id", "inconnu")
        self._draw_text(surface, f"ID de la partie : {match_id}", 220)

        
        self.map_renderer.draw(surface)
        
        players = match.get("players", [])
        
        for player in players:
            grid_x = player.get("position_x", 0)
            grid_y = player.get("position_y", 0)
            
            center = self.map_renderer.grid_to_pixel_center(surface, grid_x, grid_y)
            
            pygame.draw.circle(surface, (255, 220, 80), center, 16)
            
        monsters = match.get("monsters", [])
        
        for monster in monsters:
            grid_x = monster.get("pos_x", 0)
            grid_y = monster.get("pos_y", 0)
            
            center = self.map_renderer.grid_to_pixel_center(surface, grid_x, grid_y)
            
            pygame.draw.circle(surface, (200, 60, 60), center, 14)
            
        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 460))
            surface.blit(message_surface, message_rect)
            
        if self.is_game_menu_open:
            self.draw_game_menu(surface)
        
        if self.is_result_overlay_open:
            self.overlay_result(surface)
            
        
    def _draw_text(self, surface, text, y, font=None):
        if font is None:
            font = self.font_normal

        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text_surface, text_rect)
        
    def set_message(self, message):
        self.message = message
        
    def draw_game_menu(self, surface):
        match = self.app.session.active_match or {}
        user = self.app.session.user or {}

        is_owner = user.get("user_id") == match.get("owner_user_id")
        
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_normal.render("Menu de partie", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)

        self.resume_button.draw(surface)
        if is_owner:
            self.save_button.draw(surface)
        self.quit_button.draw(surface)
        
    def overlay_result(self, surface):
        match = self.app.session.active_match or {}
        
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        
        resultat = match.get("resultat partie", "Partie terminée")
        
        title_surface = self.font_normal.render(resultat, True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
        surface.blit(title_surface, title_rect)
        
        end_reason = match.get("end_reason")
        self._draw_text(surface, f"fin de partie : {end_reason}", 230, font=self.font_small)
        
        players = match.get("players", [])
        players = sorted(players, key=lambda player: player.get("score", 0), reverse=True)


        if not players:
            self._draw_text(surface, "Aucun score disponible.", 310, font=self.font_small)
        else:
            for index, player in enumerate(players):
                player_id = (
                    player.get("player_id")
                )
                
                score = player.get("player_score", 0)
                
                text = f"{index + 1}. {player_id} - {score} pts"
                self._draw_text(surface, text, 310 + index * 35, font=self.font_small)
        
        self.result_quit_button.draw(surface)
        