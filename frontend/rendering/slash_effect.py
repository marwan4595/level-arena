import math
import pygame


class SlashEffect:
    """Effet visuel bref (arc blanc en croissant) affiché quand un coup porte, sans image dédiée."""

    DURATION = 0.2 # secondes

    def __init__(self, grid_position: tuple[float, float], size: int = 48):
        self.grid_position = grid_position
        self.size = size
        self.elapsed = 0.0

    def update(self, dt: float) -> None:
        """Fait avancer le temps de vie de l'effet."""
        self.elapsed += dt

    def is_finished(self) -> bool:
        """True une fois DURATION écoulée : l'effet peut être retiré."""
        return self.elapsed >= self.DURATION

    def draw(self, surface: pygame.Surface, center_position: tuple[int, int]) -> None:
        """Dessine le croissant, qui s'estompe (transparence croissante) au fil de sa durée de vie."""
        progress = min(self.elapsed / self.DURATION, 1.0)
        alpha = int(255 * (1 - progress))

        effect_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        rect = pygame.Rect(0, 0, self.size, self.size)
        pygame.draw.arc(effect_surface, (255, 255, 255, alpha), rect, math.radians(-40), math.radians(130), width=4)

        surface.blit(effect_surface, effect_surface.get_rect(center=center_position))
