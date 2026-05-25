from frontend.config import WINDOW_WIDTH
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
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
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
        
    def _draw_text(self, surface, text, y, font=None):
        if font is None:
            font = self.font_normal

        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text_surface, text_rect)
        