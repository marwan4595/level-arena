from frontend.controllers.map_grid_editor_controller import MapGridEditorController
from frontend.ui.button import Button
from frontend.ui.text_input import TextInput
from frontend.views.base_view import BaseView
from frontend.config import WINDOW_WIDTH, WINDOW_HEIGHT
from frontend.rendering.map_renderer import MapRenderer, DUNGEON_ASSETS_FOLDER
import pygame

FRAMES_DIR = DUNGEON_ASSETS_FOLDER + "frames"
VOID_COLOR = (20, 20, 20) # couleur de fond du jeu (game_app.py) : ce qui s'affiche vraiment quand rien n'est dessiné

class MapGridEditorView(BaseView):
    def __init__(self, app, largeur, longueur):
        super().__init__(app)
        
        self.message = ""
        
        self.TILE_SIZE = 32
        
        self.camera_x = 0
        self.camera_y = 0
        self.is_moving = False
        self.is_painting = False
        
        
        self.largeur = largeur
        self.longueur = longueur
        
        # cree une liste à deux dimension
        self.layout = [[" " for _ in range(self.largeur)] for _ in range(self.longueur)]
        
        self.font_normal = pygame.font.Font(None, 32)
        
        # palette en rangée horizontale, centrée en bas de l'écran
        palette_labels = [".", "#", " ", "S", "M"]
        button_width = 70
        button_gap = 10
        palette_width = len(palette_labels) * button_width + (len(palette_labels) - 1) * button_gap
        palette_start_x = (WINDOW_WIDTH - palette_width) // 2
        palette_y = WINDOW_HEIGHT - 70

        self.list_tile = [
            Button(
                x = palette_start_x + index * (button_width + button_gap),
                y = palette_y,
                width = button_width,
                height = 50,
                text = label,
                font = self.font_normal
            )
            for index, label in enumerate(palette_labels)
        ]
        
        self.selected_tile = "#" # Mur selectionné par defaut

        # aperçus de palette = les vraies images du jeu, pas des caractères, pour que
        # le joueur voie exactement ce qu'il place (mur, sol, spawn joueur/monstre)
        preview_size = (42, 42) # carré, quelle que soit la largeur du bouton
        reference_renderer = MapRenderer(layout=[" "]) # juste pour récupérer les vraies tuiles déjà générées

        void_preview = pygame.Surface(preview_size)
        void_preview.fill(VOID_COLOR)

        player_preview = pygame.image.load(f"{FRAMES_DIR}/knight_m_idle_anim_f0.png").convert_alpha()
        monster_preview = pygame.image.load(f"{FRAMES_DIR}/goblin_idle_anim_f0.png").convert_alpha()

        self.tile_preview_by_character = {
            ".": pygame.transform.scale(reference_renderer.floor_tile_variants[0], preview_size),
            "#": pygame.transform.scale(reference_renderer.wall_tile_top_bottom, preview_size),
            " ": void_preview,
            "S": pygame.transform.scale(player_preview, preview_size),
            "M": pygame.transform.scale(monster_preview, preview_size),
        }
        
        self.is_save_popup_open = False

        # bouton d'ouverture du popup : coin haut-droit de l'écran principal
        self.save_button = Button(
            x = WINDOW_WIDTH - button_width - 20,
            y = 20,
            width = button_width,
            height = 50,
            text = "Save",
            font = self.font_normal
        )

        # popup centré : champ de nom, puis back (gauche) / confirm (droite) en dessous
        self.name_map_input = TextInput(
            x = WINDOW_WIDTH // 2 - 200,
            y = WINDOW_HEIGHT // 2 - 20,
            width = 400,
            height = 40,
            font = self.font_normal,
            placeholder = "Nom de la map"
        )
        self.back_save_button = Button(
            x = WINDOW_WIDTH // 2 - 90,
            y = WINDOW_HEIGHT // 2 + 40,
            width = button_width,
            height = 50,
            text = "Back",
            font = self.font_normal
        )
        self.confirm_save_button = Button(
            x = WINDOW_WIDTH // 2 + 20,
            y = WINDOW_HEIGHT // 2 + 40,
            width = button_width,
            height = 50,
            text = "Confirm",
            font = self.font_normal
        )
        
        # symétrique de save_button (coin haut-gauche au lieu de haut-droit)
        self.back_map_editor_button = Button(
            x = 20,
            y = 20,
            width = button_width,
            height = 50,
            text = "back",
            font = self.font_normal
        )

        self.controller = MapGridEditorController(app, self)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.is_moving = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            self.is_moving = False
        
        if event.type == pygame.MOUSEMOTION and self.is_moving == True:
            dx, dy = event.rel
            self.camera_x -= dx
            self.camera_y -= dy
            
        if self.is_save_popup_open:
            self.name_map_input.handle_event(event)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.back_save_button.is_clicked(event.pos):
                    self.is_save_popup_open = False
                elif self.confirm_save_button.is_clicked(event.pos):
                    self.controller.save_map()
            return # popup ouvert : ignore les clics sur la grille/palette en dessous

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for tile in self.list_tile:
                if tile.is_clicked(event.pos):
                    self.selected_tile = tile.text
                    return

            if self.save_button.is_clicked(event.pos):
                self.is_save_popup_open = True
                return
            
            if self.back_map_editor_button.is_clicked(event.pos):
                self.controller.back_map_editor()
                return

            self.is_painting = True
            colonne, ligne = self._pixel_to_grid(pixel_x=event.pos[0], pixel_y=event.pos[1])

            if colonne >= 0 and colonne < self.largeur and ligne >= 0 and ligne < self.longueur:
                self.layout[ligne][colonne] = self.selected_tile
                
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_painting = False
        
        if event.type == pygame.MOUSEMOTION and self.is_painting == True:
            colonne, ligne = self._pixel_to_grid(pixel_x=event.pos[0], pixel_y=event.pos[1])

            if colonne >= 0 and colonne < self.largeur and ligne >= 0 and ligne < self.longueur:
                self.layout[ligne][colonne] = self.selected_tile            
            
            
            
    
    def draw(self, surface):
        for row_index, row in enumerate(self.layout):
            for column_index, tile in enumerate(row):
                x = column_index * self.TILE_SIZE - self.camera_x
                y = row_index * self.TILE_SIZE - self.camera_y
                
                if tile == " ": # case vide : contour pour la distinguer du fond hors grille
                    pygame.draw.rect(surface, (255, 255, 255), pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE), width=1)
                else:
                    tile_image = pygame.transform.scale(self.tile_preview_by_character["."], (self.TILE_SIZE, self.TILE_SIZE))
                    surface.blit(tile_image, (x, y))
                    if tile == "#":
                        tile_image = pygame.transform.scale(self.tile_preview_by_character["#"], (self.TILE_SIZE, self.TILE_SIZE))
                        surface.blit(tile_image, (x, y))
                    elif tile == "S":
                        tile_image = pygame.transform.scale(self.tile_preview_by_character["S"], (self.TILE_SIZE, self.TILE_SIZE))
                        surface.blit(tile_image, (x, y))
                    elif tile == "M":
                        tile_image = pygame.transform.scale(self.tile_preview_by_character["M"], (self.TILE_SIZE, self.TILE_SIZE))
                        surface.blit(tile_image, (x, y))
        
        for tile in self.list_tile:
            tile.draw(surface)
            preview = self.tile_preview_by_character[tile.text]
            preview_rect = preview.get_rect(center=tile.get_rect().center)
            surface.blit(preview, preview_rect)

        self.save_button.draw(surface)
        self.back_map_editor_button.draw(surface)

        if self.is_save_popup_open:
            self.draw_save_popup(surface)
            
            
    def set_message(self, message):
            self.message = message

    def _pixel_to_grid(self, pixel_x, pixel_y):
        #position de la souris en pixel + l'ecart camera x ou y, le tout diviser par la taille d'une tuile
        colonne = (pixel_x + self.camera_x) // self.TILE_SIZE
        ligne = (pixel_y + self.camera_y) //  self.TILE_SIZE
        
        return (colonne, ligne)
    
    def draw_save_popup(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_normal.render("Save Map", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60))
        surface.blit(title_surface, title_rect)

        self.name_map_input.draw(surface)
        self.back_save_button.draw(surface)
        self.confirm_save_button.draw(surface)
        self.save_button.draw(surface)
        self.back_save_button.draw(surface)
        self.confirm_save_button.draw(surface)
        
        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 120))
            surface.blit(message_surface, message_rect)

        