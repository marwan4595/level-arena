

import pygame
from frontend.config import WINDOW_WIDTH
from frontend.ui.button import Button
from frontend.ui.text_input import TextInput
from frontend.views.base_view import BaseView
from frontend.controllers.login_controller import LoginController


class LoginView(BaseView):
    def __init__(self, app):
        super().__init__(app)
        
        self.font_title = pygame.font.Font(None, 64)
        self.font_normal = pygame.font.Font(None, 32)
        
        self.user_id_input = TextInput(
            x=440,
            y=220,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="User ID"
        )
        self.username_input = TextInput(
            x=440,
            y=290,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="Username"
        )
        
        self.password_input = TextInput(
            x=440,
            y=360,
            width=400,
            height=50,
            font=self.font_normal,
            placeholder="password"
        )

        self.login_button = Button(
            x=440,
            y=430,
            width=180,
            height=50,
            text="Login",
            font=self.font_normal
        )
        self.register_button = Button(
            x=660,
            y=430,
            width=180,
            height=50,
            text="Register",
            font=self.font_normal
        )
        self.message = ""
        self.controller = LoginController(app, self)
        
        
        
    def handle_event(self, event):
        self.user_id_input.handle_event(event)
        self.username_input.handle_event(event)
        self.password_input.handle_event(event)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.login_button.is_clicked(event.pos):
                self.controller.login()
                    
            if self.register_button.is_clicked(event.pos):
                self.controller.register()
                    
    def update(self, dt):
        pass
    
    def draw(self, surface):
        title_surface = self.font_title.render("Level Arena", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 120))
        surface.blit(title_surface, title_rect)

        self.user_id_input.draw(surface)
        self.username_input.draw(surface)
        self.password_input.draw(surface)
        self.login_button.draw(surface)
        self.register_button.draw(surface)

        if self.message:
            message_surface = self.font_normal.render(self.message, True, (255, 220, 120))
            message_rect = message_surface.get_rect(center=(WINDOW_WIDTH // 2, 520))
            surface.blit(message_surface, message_rect)
            
    def set_message(self, message):
        self.message = message
       
                       