import pygame
from frontend.config import WINDOW_WIDTH
from frontend.ui.button import Button
from frontend.ui.text_input import TextInput
from frontend.ui.toggle_switch import ToggleSwitch
from frontend.views.base_view import BaseView
from frontend.controllers.match_config_controller import MatchConfigController


class MatchConfigView(BaseView):
    def __init__(self, app):
        super().__init__(app)

        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)

        self.max_player_input = TextInput(
            x=440,
            y=220,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="Nombre max de joueurs",
            numeric_only=True
        )

        self.is_public_input = ToggleSwitch(
            x=440,
            y=310,
            width=90,
            height=45,
            initial_value=True
        )

        self.seed_input = TextInput(
            x=440,
            y=560,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="Seed optionnelle",
            numeric_only=True
        )

        self.confirm_button = Button(
            x=440,
            y=640,
            width=180,
            height=50,
            text="Confirmer",
            font=self.font_normal
        )

        self.back_button = Button(
            x=660,
            y=640,
            width=180,
            height=50,
            text="Retour",
            font=self.font_normal
        )
        
        self.next_map_button = Button(
            x=440,
            y=450,
            width=240,
            height=50,
            text="Map suivante",
            font=self.font_normal
        )
        
        self.message = ""
        self.maps = []
        self.selected_map_index = 0

        self.controller = MatchConfigController(app, self)
        self.controller.load_maps()
        

    def handle_event(self, event):
        self.max_player_input.handle_event(event)
        self.is_public_input.handle_event(event)
        self.seed_input.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.confirm_button.is_clicked(event.pos):
                self.controller.create_match()

            if self.back_button.is_clicked(event.pos):
                self.controller.back_to_main_menu()
            
            if self.next_map_button.is_clicked(event.pos):
                self.controller.select_next_map()

    def update(self, dt):
        pass

    def draw(self, surface):
        title_surface = self.font_title.render("Config de la partie", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 120))
        surface.blit(title_surface, title_rect)

        self.max_player_input.draw(surface)

        public_label_surface = self.font_normal.render("Partie publique", True, (255, 255, 255))
        public_label_rect = public_label_surface.get_rect(midleft=(550, 332))
        surface.blit(public_label_surface, public_label_rect)

        self.is_public_input.draw(surface)
        self.seed_input.draw(surface)
        
        if not self.maps:
            map_text = "Map : aucune map disponible"
        else:
            current_map = self.maps[self.selected_map_index]
            map_name = current_map.get("name", "Map inconnue")
            map_text = f"Map : {map_name}"
        
        text_surface = self.font_normal.render(map_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(midleft=(440, 400))
        surface.blit(text_surface, text_rect)

        self.next_map_button.draw(surface)
        self.confirm_button.draw(surface)
        self.back_button.draw(surface)

        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 550))
            surface.blit(message_surface, message_rect)

    def set_message(self, message):
        self.message = message
        
    def _draw_text(self, surface, text, y, font=None):
        if font is None:
            font = self.font_normal

        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y))
        surface.blit(text_surface, text_rect)