import pygame


class TextInput:
    """
    Composant de champ de saisie réutilisable pour les vues Pygame.

    Le champ peut recevoir le focus avec un clic souris, gérer la saisie clavier,
    supprimer du texte avec Backspace et s'afficher avec un placeholder quand il est vide.
    """

    def __init__(
        self,
        x,
        y,
        width,
        height,
        font,
        text="",
        placeholder="",
        is_active=False,
        color=(60, 60, 60),
        active_color=(90, 90, 90),
        text_color=(255, 255, 255),
        placeholder_color=(150, 150, 150),
        numeric_only=False
    ):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.font = font
        self.text = text
        self.placeholder = placeholder
        self.is_active = is_active
        self.color = color
        self.active_color = active_color
        self.text_color = text_color
        self.placeholder_color = placeholder_color
        self.numeric_only = numeric_only
        
    def get_rect(self):
        """
        Retourne la zone du champ sous forme de rectangle Pygame.

        Cette zone sert à dessiner le champ et à détecter si la souris clique dedans.
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def handle_event(self, event):
        """
        Traite les événements Pygame liés au champ de saisie.

        Un clic dans le champ active la saisie.
        Un clic en dehors désactive la saisie.
        Quand le champ est actif, les touches clavier modifient le texte.
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.is_active = self.get_rect().collidepoint(event.pos)
                
        if event.type == pygame.KEYDOWN and self.is_active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif not self.numeric_only or event.unicode.isdigit():
                self.text += event.unicode
                
    def draw(self, surface):
        """
        Dessine le champ de saisie sur la surface donnée.

        Le champ change de couleur lorsqu'il est actif.
        Si aucun texte n'est saisi, le placeholder est affiché.
        """
        rect = self.get_rect()

        if self.is_active:
            pygame.draw.rect(surface, self.active_color, rect)
        else:
            pygame.draw.rect(surface, self.color, rect)
            
        if self.text:
            text_surface = self.font.render(self.text, True, self.text_color)
        else:
            text_surface = self.font.render(self.placeholder, True, self.placeholder_color)

        surface.blit(text_surface, (self.x + 10, self.y + 10))