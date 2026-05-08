class ScreenManager:
    def __init__(self, current_view = None):
        self.current_view = current_view

    #sert à changer de view
    def set_view(self, view):
        self.current_view = view
        
    #sert à transmettre les evenements Pygame à l'ecran actuel(clic de souris, touche clavier...)
    def handle_event(self, event):
        if self.current_view is not None:
            self.current_view.handle_event(event)
    
    #sert à mettre à jour la logique de l'ecran actuel (dit represente le temps ecoulé depuis la derniere frame)    
    def update(self, dt):
        if self.current_view is not None:
            self.current_view.update(dt)
    
    #sert à demander à la vue actuel de se dessiner dans la fenetre pygame (surface est la fenetre sur laquel elle dessine)
    def draw(self, surface):
        if self.current_view is not None:
            self.current_view.draw(surface)
    