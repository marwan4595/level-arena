import pygame


class Button:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        text,
        font,
        color=(80, 80, 80),
        text_color=(255, 255, 255)
    ):
        self.x = x 
        self.y = y 
        self.width = width
        self.height = height
        self.text = text
        self.font = font
        self.color = color
        self.text_color = text_color
    
    # retourne un rectangle Pygame representant la zone du bouton
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    # savoir si la position de la souris est dans le bouton
    def is_clicked(self, mouse_pos):
        return self.get_rect().collidepoint(mouse_pos)
    
    # dessiner un bouton sur la fenetre
    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.get_rect()) #dessine un rectangle
        
        text_surface = self.font.render(self.text, True, (255,255,255)) # cree une image contenant le text
        text_rect = text_surface.get_rect(center=self.get_rect().center) # centre le text dans le rectangle du bouton
        
        surface.blit(text_surface, text_rect) #dessine une surface sur une autre surface