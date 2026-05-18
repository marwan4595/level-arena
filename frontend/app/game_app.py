import pygame

from frontend.config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, APP_TITLE
from frontend.app.screen_manager import ScreenManager
from frontend.services.api_client import ApiClient
from frontend.models.client_session import ClientSession
from frontend.services.realtime_client import RealTimeClient

from frontend.views.login_view import LoginView

class GameApp:
    def __init__(self):
        pygame.init() # démarre les modules Pygame (fenetre, event, clavier, souris, affichage, ...)
        pygame.display.set_caption(APP_TITLE) # ce met le titre de la fenetre windows

        self.window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT)) # ca cree la vrai fenetre Pygame
        self.clock = pygame.time.Clock() # sert à contrôler les FPS (image par seconde)
        self.running = True #garde l'application ouverte

        self.api_client = ApiClient() # pour appler le backend FastApi
        self.session = ClientSession() # garde le token, l'utilisateur connecté et le match actif côté client
        self.realtime_client = RealTimeClient(self) #pour mettre à jour l'etat du match en temps reel

        self.screen_manager = ScreenManager() # gere la view actuel
        self.screen_manager.set_view(LoginView(self))
        
        
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000 # millisecondes
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.screen_manager.handle_event(event)
                    
            self.screen_manager.update(dt)
            
            self.window.fill((20, 20, 20)) # rempli la fenetre avec une couleur de fond
            
            self.screen_manager.draw(self.window)
            
            pygame.display.flip()
            
        pygame.quit()