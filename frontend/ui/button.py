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
        text_color=(255, 255, 255),
        hover_color=(100,100,100),
        pressed_color=(50, 50, 50)
    ):
        self.x = x 
        self.y = y 
        self.width = width
        self.height = height
        self.text = text
        self.font = font
        self.color = color
        self.text_color = text_color
        self.hover_color = hover_color
        self.pressed_color = pressed_color
    
    # retourne un rectangle Pygame representant la zone du bouton
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    # savoir si la position de la souris est dans le bouton
    def is_clicked(self, mouse_pos):
        return self.get_rect().collidepoint(mouse_pos)
    
    # dessiner un bouton sur la fenetre
    def draw(self, surface):
        button_color = self.color
        
        if self.is_hovered():
            button_color = self.hover_color
            if pygame.mouse.get_pressed()[0]: #[0] = clic gauche
                button_color = self.pressed_color
            
        pygame.draw.rect(surface, button_color, self.get_rect()) #dessine un rectangle
        
        text_surface = self.font.render(self.text, True, (255,255,255)) # cree une image contenant le text
        text_rect = text_surface.get_rect(center=self.get_rect().center) # centre le text dans le rectangle du bouton
        
        surface.blit(text_surface, text_rect) #dessine une surface sur une autre surface
    
    #savoir si la souris est actuellement au dessus du bouton  
    def is_hovered(self):
        mouse_pos = pygame.mouse.get_pos()
        return self.get_rect().collidepoint(mouse_pos)