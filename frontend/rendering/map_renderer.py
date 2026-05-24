import pygame
class MapRenderer:
    TILE_SIZE = 48
    
    MAP_LAYOUT = [
        "##########",
        "#........#",
        "#...S....#",
        "#........#",
        "##########",
    ]
    
    TILE_COLORS = {
        "#": (80, 80, 80), # mur
        ".": (45, 120, 60), # sol
        "S": (45, 90, 150), # spawn
    }
    
    def __init__(self):
        self.rows = len(self.MAP_LAYOUT)
        self.columns = len(self.MAP_LAYOUT[0])
        self.width = self.columns * self.TILE_SIZE # calcule la largeur totale de la map en pixels
        self.height = self.rows * self.TILE_SIZE # calcule la hauteur totale de la map en pixels
        
    def draw(self, surface):
        offset_x = (surface.get_width() - self.width) // 2 # centre la map horizontalement dans la fenêtre
        offset_y = 130
        
        for row_index, row in enumerate(self.MAP_LAYOUT):
            for column_index, tile in enumerate(row):
                # calcule la position en pixels de la tuile
                x = offset_x + column_index * self.TILE_SIZE
                y = offset_y + row_index * self.TILE_SIZE
                
                # crée le carré de la tuile
                tile_rect = pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE)
                color = self.TILE_COLORS.get(tile, (255,0,255))
                
                pygame.draw.rect(surface, color, tile_rect)
                pygame.draw.rect(surface, (20, 20, 20), tile_rect, 1) # dessine juste une bordure autour de chaque case pour voir la grille
    
    # donne une position de la case dans la grille et retourne une position en pixels du centre de cette case          
    def grid_to_pixel_center(self, surface, grid_x, grid_y):
        offset_x = (surface.get_width() - self.width) // 2
        offset_y = 130
        
        pixel_x = offset_x + grid_x * self.TILE_SIZE + self.TILE_SIZE // 2 # + self.TILE_SIZE // 2 pour le dessiner au centre de la case
        pixel_y = offset_y + grid_y * self.TILE_SIZE + self.TILE_SIZE // 2
        
        return pixel_x, pixel_y
        
     
       