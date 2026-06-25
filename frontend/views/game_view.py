from frontend.config import WINDOW_WIDTH
from frontend.controllers.game_controller import GameController
from frontend.ui.button import Button
from frontend.views.base_view import BaseView
from frontend.rendering.map_renderer import MapRenderer
from frontend.rendering.entity_sprite import EntitySprite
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
        
        self.player_sprites_by_player_id = {} # stocke un sprite animé différent pour chaque player
        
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
        
        players = match.get("players", [])
        self._cleanup_player_sprites(players)
            
        for player_sprite in self.player_sprites_by_player_id.values():
            player_sprite.update(dt) #fait avancer l'animation de chaque joueur
    
    def draw(self, surface):
        match = self.app.session.active_match or {}
        match_id = match.get("match_id", "inconnu")
        self._draw_text(surface, f"ID de la partie : {match_id}", 220)

        
        self.map_renderer.draw(surface)
        
        players = match.get("players", [])
        
        for player in players:
            grid_x = player.get("position_x", 0)
            grid_y = player.get("position_y", 0)
            
            center = self.map_renderer.grid_to_pixel_center(surface, grid_x, grid_y) # convertit grille vers pixels
            
            player_id = player.get("player_id")
            player_sprite = self._get_player_sprite(player_id) # recupere le sprite lié à ce joueur 
            player_sprite.draw(surface, center) #dessine le joueur avec son sprite
            
        monsters = match.get("monsters", [])
        
        for monster in monsters:
            grid_x = monster.get("pos_x", 0)
            grid_y = monster.get("pos_y", 0)
            
            center = self.map_renderer.grid_to_pixel_center(surface, grid_x, grid_y)
            
            pygame.draw.circle(surface, (200, 60, 60), center, 14)
            
        self.draw_hud(surface, match)
            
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
        
    def _get_current_player(self, match):
        user = self.app.session.user or {}
        user_id = user.get("user_id")
        
        for player in match.get("players", []):
            if player.get("player_id") == user_id:
                return player
        
        return None
    
    def _draw_hud_line(self, surface, text, x, y, font=None):
        if font is None:
            font = self.font_small
        
        text_surface = font.render(text, True, (255, 255, 255))
        surface.blit(text_surface, (x, y))
        
    def draw_hud(self, surface, match):
        current_player = self._get_current_player(match)
        
        monsters = match.get("monsters", [])
        alive_monsters = [
            monster for monster in monsters
            if monster.get("current_state") != "dead"
        ]
        
        panel_x = 20
        panel_y = 20
        panel_width = 260
        panel_height = 120
        
        hud_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        hud_surface.fill((0, 0, 0, 150))
        surface.blit(hud_surface, (panel_x, panel_y))
        
        text_x = panel_x + 15
        text_y = panel_y + 15
        
        if current_player is None:
            self._draw_hud_line(surface, "Joueur : inconnu", text_x, text_y)
            return
        
        player_id = current_player.get("player_id")
        hp = current_player.get("player_hp", 0)
        score = current_player.get("player_score", 0)
        
        self._draw_hud_line(surface, f"Joueur : {player_id}", text_x, text_y)
        self._draw_hud_line(surface, f"PV : {hp}", text_x, text_y + 28)
        self._draw_hud_line(surface, f"Score : {score}", text_x, text_y + 56)
        self._draw_hud_line(surface, f"Monstres : {len(alive_monsters)}/{len(monsters)}", text_x, text_y + 84)

    
    def _create_player_sprite(self) -> EntitySprite:
        return EntitySprite(
            animation_paths={
                "idle": "frontend/assets/vendor/craftpix/player_male/PNG/Sword_Idle/Sword_Idle_full.png",
                "walk": "frontend/assets/vendor/craftpix/player_male/PNG/Sword_Walk/Sword_Walk_full.png",
                "attack": "frontend/assets/vendor/craftpix/player_male/PNG/Sword_attack/Sword_attack_full.png",
            },
            default_action="idle",
            default_direction="down",
            frame_size=64,
            display_size=64,
        )
        
    def _get_player_sprite(self, player_id: str | int) -> EntitySprite:
        if player_id not in self.player_sprites_by_player_id:
            self.player_sprites_by_player_id[player_id] = self._create_player_sprite() # crée le sprite si le joueur n'en a pas encore
            
        return self.player_sprites_by_player_id[player_id] #retourne le sprite du joueur
    
    def _cleanup_player_sprites(self, players: list[dict]) -> None:
        active_player_ids = {player.get("player_id") for player in players} # récupère les player encore active dans le match
        
        for player_id in list(self.player_sprites_by_player_id.keys()):
            if player_id not in active_player_ids:
                del self.player_sprites_by_player_id[player_id] #supprime le sprite d'un player qui n'est plus dans la partie