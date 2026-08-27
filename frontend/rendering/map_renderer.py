import pygame

DUNGEON_BASE_PATH = "frontend/assets/vendor/0x72_dungeon/0x72_DungeonTilesetII_v1.7/"
WALL_TILESET_PATH = DUNGEON_BASE_PATH + "atlas_walls_low-16x16.png"
FLOOR_TILESET_PATH = DUNGEON_BASE_PATH + "atlas_floor-16x16.png"
SOURCE_TILE_SIZE = 16

HORIZONTAL_WALL_TILE_POSITION = (2, 3) # mur du haut/bas (texture de briques "de face")
VERTICAL_WALL_TILE_POSITION = (0, 1) # mur de gauche/droite (colonne verticale)

# plusieurs variantes de sol (texture de terre battue légèrement différente à chaque
# fois) pour éviter d'avoir la même tuile partout, sans que ce soit visible/étrange
FLOOR_VARIANT_POSITIONS = [(0, 0), (2, 0), (0, 1), (2, 1)] # (colonne, ligne) dans atlas_floor-16x16.png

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
        # charge les tilesets une seule fois et prépare les images pour chaque type de tuile de la grille
        wall_tileset = pygame.image.load(WALL_TILESET_PATH).convert_alpha()
        floor_tileset = pygame.image.load(FLOOR_TILESET_PATH).convert_alpha()

        self.horizontal_wall_tile = self._extract_and_scale_tile(wall_tileset, HORIZONTAL_WALL_TILE_POSITION)
        self.vertical_wall_tile = self._extract_and_scale_tile(wall_tileset, VERTICAL_WALL_TILE_POSITION)
        self.floor_variants = [
            self._extract_and_scale_tile(floor_tileset, position)
            for position in FLOOR_VARIANT_POSITIONS
        ]

    def _floor_variant(self, row_index: int, column_index: int) -> pygame.Surface:
        # variante déterministe selon la position, pour éviter d'avoir la même tuile partout
        index = (row_index * 11 + column_index * 5) % len(self.floor_variants)
        return self.floor_variants[index]

    def _wall_tile(self, row_index: int, column_index: int) -> pygame.Surface:
        """
        Choisit la tuile de mur verticale ou horizontale en regardant les cases voisines
        (pas juste le bord de la carte) : ça marche pour n'importe quelle forme de donjon,
        pas seulement un simple rectangle.
        """
        if self._is_wall(row_index - 1, column_index) or self._is_wall(row_index + 1, column_index):
            return self.vertical_wall_tile # un mur au-dessus ou en-dessous -> ce mur continue verticalement

        return self.horizontal_wall_tile

    def _is_wall(self, row_index: int, column_index: int) -> bool:
        """True si la case donnée existe et contient un mur ('#')."""
        if row_index < 0 or row_index >= self.rows:
            return False
        if column_index < 0 or column_index >= self.columns:
            return False

        return self.layout[row_index][column_index] == "#"

    def _extract_and_scale_tile(self, tileset: pygame.Surface, position: tuple[int, int]) -> pygame.Surface:
        # découpe une tuile 16x16 à la position donnée, puis l'agrandit à TILE_SIZE (48x48)
        column, row = position
        source_rect = pygame.Rect(
            column * SOURCE_TILE_SIZE,
            row * SOURCE_TILE_SIZE,
            SOURCE_TILE_SIZE,
            SOURCE_TILE_SIZE,
        )
        tile = tileset.subsurface(source_rect).copy()
        return pygame.transform.scale(tile, (self.TILE_SIZE, self.TILE_SIZE))

    def draw(self, surface):
        offset_x = (surface.get_width() - self.width) // 2 # centre la map horizontalement dans la fenêtre
        offset_y = 130
        
        if not self.layout:
            return
        
        for row_index, row in enumerate(self.layout):
            for column_index, tile in enumerate(row):
                # calcule la position en pixels de la tuile
                x = offset_x + column_index * self.TILE_SIZE
                y = offset_y + row_index * self.TILE_SIZE
                
                if tile in (".", "S"):
                    tile_image = self._floor_variant(row_index, column_index)
                elif tile == "#":
                    tile_image = self._wall_tile(row_index, column_index)
                else:
                    tile_image = None

                tile_rect = pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE)

                if tile_image is not None:
                    surface.blit(tile_image, (x, y))
                else:
                    # caractère de tuile inconnu : on le signale en magenta plutôt que de planter
                    pygame.draw.rect(surface, (255, 0, 255), tile_rect)
    
    # donne une position de la case dans la grille et retourne une position en pixels du centre de cette case          
    def grid_to_pixel_center(self, surface, grid_x, grid_y):
        offset_x = (surface.get_width() - self.width) // 2
        offset_y = 130
        
        pixel_x = offset_x + grid_x * self.TILE_SIZE + self.TILE_SIZE // 2 # + self.TILE_SIZE // 2 pour le dessiner au centre de la case
        pixel_y = offset_y + grid_y * self.TILE_SIZE + self.TILE_SIZE // 2
        
        return pixel_x, pixel_y
        
     
       