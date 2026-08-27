import pygame

from frontend.rendering.animated_sprite import AnimatedSprite


class EntitySprite:
    """
    Sprite animé d'un personnage/monstre (pack 0x72 : chaque frame est un
    fichier PNG séparé, pas une feuille découpée par direction). Gauche/droite
    est simulé en retournant l'image horizontalement ; haut/bas ne changent
    pas le sens du sprite (le pack n'a pas d'art dédié pour ça).
    """

    LOOPING_ACTIONS = {"idle", "walk"} # action qui tournent en boucle

    def __init__(
        self,
        animation_paths: dict[str, list[str]],
        default_action: str = "idle",
        display_size: int = 64,
    ):
        """
        animation_paths : { "idle": [chemin_f0, chemin_f1, ...], "walk": [...], ... }
        Charge et redimensionne toutes les frames à la création.
        """
        self.display_size = display_size
        self.frames_by_action = self._load_animations(animation_paths)

        self.current_action = default_action
        self.facing_left = False
        self.animated_sprite = AnimatedSprite(self.frames_by_action[default_action], loop=True)

    def _load_animations(self, animation_paths: dict[str, list[str]]) -> dict[str, list[pygame.Surface]]:
        """Charge et redimensionne les frames de chaque action à partir de fichiers individuels."""
        return {
            action: [self._load_frame(path) for path in paths]
            for action, paths in animation_paths.items()
        }

    def _load_frame(self, path: str) -> pygame.Surface:
        """Charge une image de frame et la redimensionne à la taille d'affichage."""
        frame = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(frame, (self.display_size, self.display_size))

    def update(self, dt: float) -> None:
        """Fait avancer l'animation, et repasse en idle une fois qu'une action non bouclée est finie."""
        self.animated_sprite.update(dt)

        if self.current_action in self.LOOPING_ACTIONS:
            return # idle/walk ne doivent pas revenir automatiquement à idle

        if self.animated_sprite.is_finished():
            self.set_animation("idle")

    def set_animation(self, action: str, direction: str | None = None) -> None:
        """Change l'action jouée. direction="left"/"right" retourne le sprite ; "up"/"down" ne changent rien."""
        if direction == "left":
            self.facing_left = True
        elif direction == "right":
            self.facing_left = False

        if action == self.current_action:
            return

        if action not in self.frames_by_action:
            raise ValueError(f"Animation inconnue : {action}")

        self.current_action = action
        loop = action in self.LOOPING_ACTIONS
        self.animated_sprite.set_animation(self.frames_by_action[action], loop=loop, reset=True)

    def draw(
        self,
        surface: pygame.Surface,
        center_position: tuple[int, int],
        alpha: int = 255,
        hurt_flash: bool = False,
    ) -> None:
        """
        Dessine la frame actuelle (retournée si à gauche). alpha (0-255) sert au fondu de
        mort, hurt_flash ajoute un flash rouge bref (pas de sprite "blessé" dans le pack).
        """
        frame = self.animated_sprite.get_current_frame()

        if self.facing_left:
            frame = pygame.transform.flip(frame, True, False)

        if hurt_flash or alpha < 255:
            frame = frame.copy() # copie pour ne pas modifier la frame originale mémorisée

        if hurt_flash:
            frame.fill((180, 40, 40, 0), special_flags=pygame.BLEND_RGB_ADD)

        if alpha < 255:
            frame.set_alpha(alpha)

        rect = frame.get_rect(center=center_position)
        surface.blit(frame, rect)
