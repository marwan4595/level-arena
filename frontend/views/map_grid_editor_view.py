from frontend.ui.button import Button
from frontend.views.base_view import BaseView
from frontend.config import WINDOW_WIDTH, WINDOW_HEIGHT
from frontend.rendering.map_renderer import MapRenderer, DUNGEON_ASSETS_FOLDER
import pygame

FRAMES_DIR = DUNGEON_ASSETS_FOLDER + "frames"
VOID_COLOR = (20, 20, 20) # couleur de fond du jeu (game_app.py) : ce qui s'affiche vraiment quand rien n'est dessiné

class MapGridEditorView(BaseView):
    def __init__(self, app, largeur, longueur):
        super().__init__(app)
        
        self.TILE_SIZE = 32
        
        self.camera_x = 0
        self.camera_y = 0
        self.is_moving = False
        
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
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.is_moving = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            self.is_moving = False
        
        if event.type == pygame.MOUSEMOTION and self.is_moving == True:
            dx, dy = event.rel
            self.camera_x -= dx
            self.camera_y -= dy
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for tile in self.list_tile:
                if tile.is_clicked(event.pos):
                    self.selected_tile = tile.text
                    return
            
            colonne, ligne = self._pixel_to_grid(pixel_x=event.pos[0], pixel_y=event.pos[1])
            
            if colonne >= 0 and colonne < self.largeur and ligne >= 0 and ligne < self.longueur:
                self.layout[ligne][colonne] = self.selected_tile
            
            
            
    
    def draw(self, surface):
        for row_index, row in enumerate(self.layout):
            for column_index, tile in enumerate(row):
                x = column_index * self.TILE_SIZE - self.camera_x
                y = row_index * self.TILE_SIZE - self.camera_y
                
                tile_image = pygame.transform.scale(self.tile_preview_by_character[tile], (self.TILE_SIZE, self.TILE_SIZE))
                surface.blit(tile_image, (x, y))

                if tile == " ": # case vide : contour pour la distinguer du fond hors grille
                    pygame.draw.rect(surface, (255, 255, 255), pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE), width=1)
        
        for tile in self.list_tile:
            tile.draw(surface)
            preview = self.tile_preview_by_character[tile.text]
            preview_rect = preview.get_rect(center=tile.get_rect().center)
            surface.blit(preview, preview_rect)
            
    def _pixel_to_grid(self, pixel_x, pixel_y):
        #position de la souris en pixel + l'ecart camera x ou y, le tout diviser par la taille d'une tuile
        colonne = (pixel_x + self.camera_x) // self.TILE_SIZE
        ligne = (pixel_y + self.camera_y) //  self.TILE_SIZE
        
        return (colonne, ligne)
        