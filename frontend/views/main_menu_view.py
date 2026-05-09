import pygame
from frontend.views.base_view import BaseView
from frontend.config import WINDOW_WIDTH


class MainMenuView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        
        self.message = ""
        
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        user = self.app.session.user or {} # evite un crash si session vide
        
        username = user.get("username", "joueur")
        score = user.get("score", 0)
        
        title_surface = self.font_title.render("Level Arena", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 120))
        surface.blit(title_surface, title_rect)

        username_surface = self.font_normal.render(
            f"connecté en tant que : {username}",
            True,
            (255, 255, 255)
        )
        username_rect = username_surface.get_rect(center=(WINDOW_WIDTH // 2, 220))
        surface.blit(username_surface, username_rect)
        
        score_surface = self.font_normal.render(
            f"Score : {score}",
            True,
            (255, 255, 255)
        )
        score_rect = score_surface.get_rect(center=(WINDOW_WIDTH // 2, 270))
        surface.blit(score_surface, score_rect)
        
        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 460))
            surface.blit(message_surface, message_rect)
        
    def set_message(self, message):
        self.message = message