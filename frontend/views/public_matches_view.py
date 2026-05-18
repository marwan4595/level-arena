import pygame

from frontend.config import WINDOW_WIDTH
from frontend.controllers.public_matches_controller import PublicMatchesController
from frontend.ui.button import Button
from frontend.views.base_view import BaseView


class PublicMatchesView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 26)
        
        self.matches = []
        self.scroll_offset = 0 # combien de pixels la liste est decalée vers le haut
        self.row_height = 90 # hauteur d'une ligne de match
        self.list_rect = pygame.Rect(220, 180, 840, 420) #zone visible de la liste
        self.join_match_entries = {}
        self.message = ""
        
        self.back_button = Button(
            x=WINDOW_WIDTH // 2 - 90,
            y=650,
            width=180,
            height=50,
            text="Retour",
            font=self.font_normal
        )
        
        self.controller = PublicMatchesController(app, self)
        self.controller.join_public_matches()
        
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for match, button in self.join_match_entries.values():
                if button.get_rect().collidepoint(event.pos):
                    self.controller.join_match(match)
                    return
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_offset -= event.y * 30
            
            # empecher de scroller trop haut ou trop bas :
            content_height = len(self.matches) * self.row_height
            max_scroll = max(0, content_height - self.list_rect.height)
            self.scroll_offset = max(0, min(self.scroll_offset, max_scroll))
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.is_clicked(event.pos):
                self.controller.back_to_main_menu()
                return
            
    def update(self, dt):
        self.controller.update_list_of_available_matches()
        
        
    def draw(self, surface):
        title_surface = self.font_title.render("Parties publiques", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 100))
        surface.blit(title_surface, title_rect)
        
        pygame.draw.rect(surface, (255, 255, 255), self.list_rect, width=2) # dessine le contour visible de la zone de liste
        
        surface.set_clip(self.list_rect)
        self.join_match_entries.clear()
        
        start_y = self.list_rect.y + 10 - self.scroll_offset # ce qui fait monter ou descendre la liste

        for index, match in enumerate(self.matches):
            match_id = match.get("match_id", "?")
            max_players = match.get("max_players", "?") 
            players_count = match.get("players_count", 0)
            game_map = match.get("game_map")
            map_name = "Aucune map" if game_map is None else game_map.get("name", "map inconnue")
            
            row_y = start_y + index * self.row_height # position vertical de la ligne actuelle
            
            # ignorer les lignes hors de la zone visible
            if row_y + self.row_height < self.list_rect.top or row_y > self.list_rect.bottom:
                continue
            
            row_rect = pygame.Rect(
                self.list_rect.x + 10,
                row_y,
                self.list_rect.width - 20,
                self.row_height - 10
            )
            pygame.draw.rect(surface, (45, 45, 45), row_rect)
            
            info_match = f"- ({match_id}) | joueurs : {players_count}/{max_players} | map : {map_name}"
            
            match_info_surface = self.font_normal.render(info_match, True, (255, 255, 255))
            match_info_rect = match_info_surface.get_rect(
                midleft=(row_rect.x + 15, row_rect.centery)
            )
            surface.blit(match_info_surface, match_info_rect)
            
            join_match_button = Button(
                x = self.list_rect.right - 160,
                y = row_y + 25,
                width = 140,
                height = 40,
                text = "Rejoindre",
                font = self.font_small
            )
            
            join_match_button.draw(surface)
            self.join_match_entries[match_id] = (match, join_match_button)
            
        surface.set_clip(None)
        
        self.back_button.draw(surface)
        
        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 460))
            surface.blit(message_surface, message_rect)
        
    def set_message(self, message):
        self.message = message