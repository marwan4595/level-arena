from frontend.views.base_view import BaseView
import pygame

class MapGridEditorView(BaseView):
    def __init__(self, app, largeur, longueur):
        super().__init__(app)
        
        self.TILE_SIZE = 32
        
        self.camera_x = 0
        self.camera_y = 0
        self.is_moving = False
        
        self.largeur = largeur
        self.longueur = longueur
        
        # cree une liste de caratere espace d'une largeur et d'une longueur defini
        self.layout = [" " * self.largeur for i in range(self.longueur)]
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.is_moving = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            self.is_moving = False
        
        if event.type == pygame.MOUSEMOTION and self.is_moving == True:
            dx, dy = event.rel
            self.camera_x -= dx
            self.camera_y -= dy     
    
    def draw(self, surface):
        for row_index, row in enumerate(self.layout):
            for column_index, tile in enumerate(row):
                x = column_index * self.TILE_SIZE - self.camera_x
                y = row_index * self.TILE_SIZE - self.camera_y
                
                pygame.draw.rect(surface, (255, 255, 255), pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE), width=1)
        