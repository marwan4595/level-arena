import pygame
import random

DUNGEON_ASSETS_FOLDER = "frontend/assets/vendor/0x72_dungeon/0x72_DungeonTilesetII_v1.7/"
FLOOR_TILESHEET_FILE = DUNGEON_ASSETS_FOLDER + "atlas_floor-16x16.png" # grille de toutes les tuiles de sol
TILE_SIZE_IN_FILE = 16 # taille (en pixels) d'UNE tuile dans le fichier ci-dessus, avant agrandissement

WALL_CHARACTERS = {"#"} # tout "#" est un mur ; l'orientation (côté, coin) est déduite des voisins

# On dessine nos propres briques, en une seule couleur unie, pour que
# ça reste cohérent peu importe la rotation.
WALL_BASE_COLOR = (90, 74, 68)
WALL_MORTAR_COLOR = (58, 46, 42) # lignes entre les briques, juste pour la texture

# plusieurs variantes de sol (texture de terre battue légèrement différente à chaque
# fois) pour éviter d'avoir la même tuile partout, sans que ce soit visible/étrange
FLOOR_TILE_POSITIONS = [(0, 0), (2, 0), (0, 1), (2, 1)] # (colonne, ligne) de chaque variante dans le fichier de sol

class MapRenderer:
    TILE_SIZE = 48

    def __init__(self, layout):
        self.layout = layout
        self.rows = len(self.layout)
        self.columns = len(self.layout[0])
        self.width = self.columns * self.TILE_SIZE # calcule la largeur totale de la map en pixels
        self.height = self.rows * self.TILE_SIZE # calcule la hauteur totale de la map en pixels

        self._load_tiles()

    def _load_tiles(self) -> None:
        # charge le fichier de sol une seule fois ; les murs sont dessinés en code (voir _draw_brick_wall_tile)
        floor_tilesheet = pygame.image.load(FLOOR_TILESHEET_FILE).convert_alpha()

        self.wall_tile_top_bottom = self._draw_brick_wall_tile()
        self.wall_tile_left_side = pygame.transform.rotate(self.wall_tile_top_bottom, 90)
        self.wall_tile_right_side = pygame.transform.flip(self.wall_tile_left_side, True, False)

        self.floor_tile_variants = [
            self._extract_and_scale_tile(floor_tilesheet, position)
            for position in FLOOR_TILE_POSITIONS
        ]

    def _draw_brick_wall_tile(self) -> pygame.Surface:
        """Dessine une tuile de mur en briques unies (une seule couleur, sans dégradé de lumière), avec fissures."""
        tile = pygame.Surface((self.TILE_SIZE, self.TILE_SIZE))
        tile.fill(WALL_BASE_COLOR)
        rng = random.Random(1) # seed fixe -> texture stable d'un lancement à l'autre
        brick_height = self.TILE_SIZE // 4
        brick_width = self.TILE_SIZE // 2
        for row in range(self.TILE_SIZE // brick_height + 1):
            y = row * brick_height
            pygame.draw.line(tile, WALL_MORTAR_COLOR, (0, y), (self.TILE_SIZE, y), 2)
            offset = brick_width // 2 if row % 2 else 0 # un rang sur deux est décalé, comme de vraies briques
            x = offset
            while x < self.TILE_SIZE:
                pygame.draw.line(tile, WALL_MORTAR_COLOR, (x, y), (x, y + brick_height), 2)
                self._draw_brick_crack(tile, rng, x, y, brick_width, brick_height)
                x += brick_width
        return tile

    def _draw_brick_crack(self, tile, rng, brick_x, brick_y, brick_width, brick_height) -> None:
        """Fissure aléatoire (une brique sur deux environ), pour casser l'aspect trop lisse d'une couleur plate."""
        if rng.random() > 0.5:
            return
        start_x = brick_x + rng.randint(2, brick_width - 2)
        start_y = brick_y + rng.randint(1, brick_height - 2)
        end_x = start_x + rng.randint(-3, 3)
        end_y = start_y + rng.randint(2, 4)
        pygame.draw.line(tile, WALL_MORTAR_COLOR, (start_x, start_y), (end_x, end_y), 1)

    def _floor_variant(self, row_index: int, column_index: int) -> pygame.Surface:
        # variante déterministe selon la position, pour éviter d'avoir la même tuile partout
        index = (row_index * 11 + column_index * 5) % len(self.floor_tile_variants)
        return self.floor_tile_variants[index]

    def _wall_tile(self, row_index: int, column_index: int) -> pygame.Surface:
        """
        Choisit l'orientation de la tuile de mur (haut/bas ou gauche/droite) en regardant les
        cases voisines. Même brique unie partout, donc pas de tuile de coin séparée à gérer.
        """
        wall_above = self._is_wall(row_index - 1, column_index)
        wall_below = self._is_wall(row_index + 1, column_index)
        wall_right = self._is_wall(row_index, column_index + 1)

        if not (wall_above or wall_below):
            return self.wall_tile_top_bottom

        if not wall_right:
            return self.wall_tile_left_side # le sol est à droite -> ce mur est le côté gauche de la salle

        return self.wall_tile_right_side # sinon (sol à gauche, ou mur épais) -> côté droit

    def _is_wall(self, row_index: int, column_index: int) -> bool:
        """True si la case donnée existe et contient un mur."""
        if row_index < 0 or row_index >= self.rows:
            return False
        if column_index < 0 or column_index >= self.columns:
            return False

        return self.layout[row_index][column_index] in WALL_CHARACTERS

    def _extract_and_scale_tile(self, tilesheet: pygame.Surface, position: tuple[int, int]) -> pygame.Surface:
        # découpe une tuile 16x16 à la position donnée, puis l'agrandit à TILE_SIZE (48x48)
        column, row = position
        source_rect = pygame.Rect(
            column * TILE_SIZE_IN_FILE,
            row * TILE_SIZE_IN_FILE,
            TILE_SIZE_IN_FILE,
            TILE_SIZE_IN_FILE,
        )
        tile = tilesheet.subsurface(source_rect).copy()
        return pygame.transform.scale(tile, (self.TILE_SIZE, self.TILE_SIZE))

    def draw(self, surface):
        offset_x = (surface.get_width() - self.width) // 2 # centre la map horizontalement dans la fenêtre
        offset_y = 130
        
        if not self.layout:
            return
        
        for row_index, row in enumerate(self.layout):
            for column_index, tile in enumerate(row):
                if tile == " ":
                    continue # espace = en dehors du donjon, rien à dessiner ici

                # calcule la position en pixels de la tuile
                x = offset_x + column_index * self.TILE_SIZE
                y = offset_y + row_index * self.TILE_SIZE

                surface.blit(self._floor_variant(row_index, column_index), (x, y))

                if tile in WALL_CHARACTERS:
                    surface.blit(self._wall_tile(row_index, column_index), (x, y))
                elif tile not in (".", "S", "M"):
                    # caractère de tuile inconnu : signalé en magenta plutôt qu'un crash
                    tile_rect = pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE)
                    pygame.draw.rect(surface, (255, 0, 255), tile_rect)
    
    # donne une position de la case dans la grille et retourne une position en pixels du centre de cette case          
    def grid_to_pixel_center(self, surface, grid_x, grid_y):
        offset_x = (surface.get_width() - self.width) // 2
        offset_y = 130
        
        pixel_x = offset_x + grid_x * self.TILE_SIZE + self.TILE_SIZE // 2 # + self.TILE_SIZE // 2 pour le dessiner au centre de la case
        pixel_y = offset_y + grid_y * self.TILE_SIZE + self.TILE_SIZE // 2
        
        return pixel_x, pixel_y
        
     
       