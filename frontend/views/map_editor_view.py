from frontend.controllers.map_editor_controller import MapEditorController
from frontend.ui.button import Button
from frontend.ui.text_input import TextInput
from frontend.views.base_view import BaseView
from frontend.config import WINDOW_WIDTH, WINDOW_HEIGHT
import pygame

class MapEditeurView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        
        self.largeur_input = TextInput(
            x=440,
            y=220,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="Largeur"
        )
        self.longueur_input = TextInput(
            x=440,
            y=290,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="Longueur"
        )
        self.continuer_button = Button(
            x=440,
            y=370,
            width=180,
            height=50,
            text="Continuer",
            font=self.font_normal
        )
        self.retour_button = Button(
            x=20,
            y=WINDOW_HEIGHT - 70,
            width=180,
            height=50,
            text="Retour",
            font=self.font_normal
        )
        
        self.message = ""
        self.controller = MapEditorController(app, self)
        
    
    def handle_event(self, event):
        self.largeur_input.handle_event(event)
        self.longueur_input.handle_event(event)
                
        if event.type == pygame.MOUSEBUTTONDOWN: 
            if self.continuer_button.is_clicked(event.pos):
                self.controller.start_map_editor()
            if self.retour_button.is_clicked(event.pos):
                self.controller.back_to_main_menu()
                            
    
    def draw(self, surface):

        self.largeur_input.draw(surface)
        self.longueur_input.draw(surface)
        self.continuer_button.draw(surface)
        self.retour_button.draw(surface)

        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 460))
            surface.blit(message_surface, message_rect)
            
    def set_message(self, message):
        self.message = message