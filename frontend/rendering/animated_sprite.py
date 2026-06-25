import pygame

class AnimatedSprite:
    """
    gère l'animation d'un sprite à partir d'une liste de frames
    
    recoit une liste de surfaces pygame deja decoupé par SpriteSheet
    """
    def __init__(
        self,
        frames: list[pygame.Surface],
        frame_duration: float = 0.12,
        loop: bool = True,
    ):
        if not frames:
            raise ValueError("une animation doit contenir au moins une frame.")
        
        self.frames = frames # liste des images qui composent l'animation
        self.frame_duration = frame_duration # durée d'affichage d'une frame en secondes
        self.loop = loop # indique si l'animation recommence automatiquement 
        
        self.current_frame_index = 0 # index de la frame actuelement affichée
        self.elapsed_time = 0.0 # temps écoulé depuis le dernier changement de frame
        self.finished = False # indique si une animation non bouclée est terminée
        
    def update(self, dt: float) -> None:
        if self.finished:
            return # si l'animation est terminée, on ne le fait plus avancer
        
        if len(self.frames) == 1:
            return # s'il n'y a qu'une seule image, il y a rien à animer
        
        self.elapsed_time += dt # ajoute le temps ecoulé depuis la dernière frame du jeu
        
        while self.elapsed_time >= self.frame_duration:
            self.elapsed_time -= self.frame_duration # garde le surplus de temps pour éviter les pertes
            self._go_to_next_frame() # passe à la frame suivante
    
    def get_current_frame(self) -> pygame.Surface:
        return self.frames[self.current_frame_index] # retourne l'image actuelement affichée
    
    def reset(self) -> None:
        self.current_frame_index = 0 # revient à la premiére frame de l'animation
        self.elapsed_time = 0.0 # remet le compteur de temps à zero
        self.finished = False # l'animation n'est plus considérée comme terminée 
        
    def set_animation(
        self,
        frames: list[pygame.Surface],
        frame_duration: float | None = None,
        loop: bool = True,
        reset: bool = True,
    ) -> None:
        if not frames:
            raise ValueError("une animation doit contenir au moins une frame")
        
        self.frames = frames # remplace les frames actuelles par celles de la nouvelle animation 
        self.loop = loop # définit si la nouvelle animation doit tourner en boucle
        
        if frame_duration is not None:
            self.frame_duration = frame_duration # change la vitesse de l'animation si demandé
        
        if reset:
            self.reset() # recommence l'animation depuis le debut
        
    def is_finished(self) -> bool:
        return self.finished # permet de savoir si une animation non-bouclée est terminée
    
    def _go_to_next_frame(self) -> None:
        self.current_frame_index += 1 # avance vers la frame suivante
        
        if self.current_frame_index < len(self.frames):
            return # si la frame existe, on continue normalement
        
        if self.loop:
            self.current_frame_index = 0 # si l'animation boucle, on revient à la premiere frame
        else:
            self.current_frame_index = len(self.frames) - 1 # sinon, on reste sur la dernière frame
            self.finished = True # l'animation non-bouclée est terminée
    