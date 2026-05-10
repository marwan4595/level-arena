import pygame


class ToggleSwitch:
    def __init__(self, x, y, width=90, height=45, initial_value=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.value = initial_value

        self.bg_on_color = (0, 220, 80)
        self.bg_off_color = (180, 180, 180)
        self.knob_color = (255, 255, 255)
        self.border_color = (80, 80, 80)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.value = not self.value

    def draw(self, surface):
        bg_color = self.bg_on_color if self.value else self.bg_off_color

        pygame.draw.rect(
            surface,
            bg_color,
            self.rect,
            border_radius=self.rect.height // 2
        )

        pygame.draw.rect(
            surface,
            self.border_color,
            self.rect,
            width=2,
            border_radius=self.rect.height // 2
        )

        radius = self.rect.height // 2 - 4
        knob_y = self.rect.centery

        if self.value:
            knob_x = self.rect.right - self.rect.height // 2
        else:
            knob_x = self.rect.left + self.rect.height // 2

        pygame.draw.circle(surface, self.knob_color, (knob_x, knob_y), radius)