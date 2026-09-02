import pygame
from frontend.controllers.main_menu_controller import MainMenuController
from frontend.ui.button import Button
from frontend.views.base_view import BaseView
from frontend.config import WINDOW_WIDTH, WINDOW_HEIGHT


class MainMenuView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        
        self.controller = MainMenuController(app, self)
        
        self.create_match_button = Button(
            x = WINDOW_WIDTH // 2 - 120,
            y = 240,
            width = 240,
            height = 50,
            text = "Créer une partie",
            font = self.font_normal
        )
        
        self.join_match_button = Button(
            x = WINDOW_WIDTH // 2 - 120,
            y = 340,
            width = 240,
            height = 50,
            text = "Rejoindre une partie",
            font = self.font_normal
        )
        
        self.reload_match_button = Button(
            x = WINDOW_WIDTH // 2 - 120,
            y = 440,
            width = 240,
            height = 50,
            text = "Charger une sauvegarde",
            font = self.font_normal
        )
        
        self.logout_button = Button(
            x = WINDOW_WIDTH // 2 - 90,
            y = 600,
            width = 180,
            height = 50,
            text = "Logout",
            font = self.font_normal
        )
        
        self.edit_map_button = Button(
            x = WINDOW_WIDTH - 240,
            y = WINDOW_HEIGHT - 70,
            width = 220,
            height = 50,
            text = "Editeur de map",
            font = self.font_normal
        )
        
        self.message = ""
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.logout_button.is_clicked(event.pos):
                self.controller.logout()
                return
            if self.create_match_button.is_clicked(event.pos):
                self.controller.open_match_config()
                return
            
            if self.join_match_button.is_clicked(event.pos):
                self.controller.open_public_matches()
            
            if self.reload_match_button.is_clicked(event.pos):
                self.controller.open_saved_matches()

            if self.edit_map_button.is_clicked(event.pos):
                self.controller.open_map_editor_config()
    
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
        
        self.create_match_button.draw(surface)
        self.join_match_button.draw(surface)
        self.reload_match_button.draw(surface)
        self.logout_button.draw(surface)
        self.edit_map_button.draw(surface)
        
        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 460))
            surface.blit(message_surface, message_rect)
        
    def set_message(self, message):
        self.message = message