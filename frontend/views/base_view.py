class BaseView:
    #app sert à donner l'accés à l'application principale
    # depuis une view pour faire ce genre de requete (self.app.screen_manager.set_view(...))
    def __init__(self, app):
        self.app = app
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        pass