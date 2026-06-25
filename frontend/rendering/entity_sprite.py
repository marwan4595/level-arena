import pygame

from frontend.rendering.animated_sprite import AnimatedSprite
from frontend.rendering.sprite_sheet import SpriteSheet

class EntitySprite:
    """
    -> charge les animations idle/walk/attack
    -> les range par direction
    -> choisit quelle animation jouer
    -> dessine la frame actuelle
    """
    
    
    LOOPING_ACTIONS = {"idle", "walk"} #action qui tournent en boucle
    
    def __init__(
        self,
        animation_paths: dict[str, str],
        default_action: str = "idle",
        default_direction: str = "down",
        frame_size: int = 64,
        display_size: int = 64,
    ):
        self.animations = {} # stocke les frames par action et par direction
        self.current_action = default_action # action actuellement jouée
        self.current_direction = default_direction # direction actuellement affichée 
        self.frame_size = frame_size # taille d'une frame dans l'image source
        self.display_size = display_size # taille d'affichage dans le jeu
        
        self._load_animations(animation_paths) # charge toutes les animations depuis les PNG
        
        start_frames = self.animlations[default_action][default_direction] # recupere les frames de départ
        self.animated_sprite = AnimatedSprite(start_frames, loop=True) # crée l'animation courante
        
    def _load_animations(self, animation_paths: dict[str, str]) -> None:
        for action, image_path in animation_paths.items():
            sprite_sheet = SpriteSheet(image_path, self.frame_size, self.frame_size) # decoupe le PNG en frames
            
            self.animations[action] = { #prépare les directions pour cette action
                "down": self._prepare_frames(sprite_sheet.get_direction_frames("down")),
                "left": self._prepare_frames(sprite_sheet.get_direction_frames("left")),
                "right": self._prepare_frames(sprite_sheet.get_direction_frames("right")),
                "up": self._prepare_frames(sprite_sheet.get_direction_frames("up")),
            }
    
    def _prepare_frames(self, frames: list[pygame.Surface]) -> list[pygame.Surface]:
        if self.display_size == self.frame_size:
            return frames # garde les frames originales si la taille d'affichage est la meme
        
        return [
            pygame.transforme.scale(frame, (self.display_size, self.display_size)) #redimensionne la frame
            for frame in frames
        ]
    
    def update(self, dt: float) -> None:
        self.animated_sprite.update(dt) # fait avancer l'animation dans le temps
        
        if self.current_action in self.LOOPING_ACTIONS:
            return # idle/walk/run ne doivent pas revenir automatiquement à idle
        
        if self.animated_sprite.is_finished():
            self.set_animation("idle", self.current_direction) # revient à idle apres attack/hurt/death
            
    def set_animation(self, action: str, direction: str | None = None) -> None:
        direction = direction or self.current_direction # garde la direction actuelle si aucune direction n'est donnée
        
        if action == self.current_action and direction == self.current_direction:
            return # évite de relancer la meme animation à chaque update
        
        if action not in self.animations:
            raise ValueError(f"Animation inconnue : {action}")
        
        if direction not in self.animations[action]:
            raise ValueError(f"Direction inconnue : {direction}")
        
        self.current_action = action # memorise la nouvelle action
        self.current_direction = direction # memorise la nouvelle direction
        
        frames = self.animations[action][direction] # récupere les frames de la nouvelle animation
        loop = action in self.LOOPING_ACTIONS # idle/walk/run bouclent, attack/death on
        
        self.animated_sprite.set_animation(frames, loop=loop, reset=True) # lance la nouvelle animation
        
    def draw(self, surface: pygame.Surface, center_position: tuple[int, int]) -> None:
        frame = self.animated_sprite.get_current_frame() # recupere l'image actuelle
        rect = frame.get_rect(center=center_position) # centre l'image sur la case de la map
        
        surface.blit(frame, rect) #dessine l'image actuelle à l'ecran
            