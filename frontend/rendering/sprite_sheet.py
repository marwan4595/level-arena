from pathlib import Path
import pygame


class SpriteSheet:
    
    """
    Represente une feuille de sprites.
    
    Une feuille de sprites est une image qui contient plusieurs petites images,
    appelées "frames", rangées sous formes de grille.
    
    le packs Craftpix utilisent généralement ce format : 
        - chaque frame fait 64 x 64 pixels
        - chaque ligne correspond à une direction
        - chaque colonne correspond à une étape de l'animation
        
    Exemple avec une image de 512 x 256 pixels : 
        
        largeur image = 512 pixels
        hauteur image = 256 pixels
        
        largeur frame = 64 pixels
        hauteur frame = 64 pixels
        
        nombre de colonnes = 512 / 64 = 8 frames
        nombre de lignes = 256 / 64 = 4 directions
        
    Convention utilisée pour les directions : 
    
        ligne 0 -> down
        ligne 1 -> left
        ligne 2 -> right
        ligne 3 -> up
    
    Cette classe sert uniquement à decouper une image en frames pas à faire l'animation
    """
    DIRECTION_ROWS = {
        "down": 0,
        "left": 1,
        "right": 2,
        "up": 3,
    }
    
    def __init__(self, image_path: str, frame_width: int = 64, frame_height: int = 64):
        self.image_path = Path(image_path)
        self.frame_width = frame_width
        self.frame_height = frame_height
        
        if not self.image_path.exists():
            raise FileNotFoundError(f"Sprite sheet introuvable : {self.image_path}")
        
        self.image = pygame.image.load(str(self.image_path)).convert_alpha()
        
        self.image_width = self.image.get_width()
        self.image_height = self.image.get_height()
        
        if self.image_width % self.frame_width != 0:
            raise ValueError(
                f"La largeur de l'image ({self.image_width}) n'est pas divisible"
                f"par la largeur d'une frame ({self.frame_width})."
            )
        
        if self.image_height % self.frame_height != 0:
            raise ValueError(
                f"La hauteur de l'image ({self.image_height}) n'est pas divisible"
                f"par la hauteur d'une frame ({self.frame_height})."
            )
        
        self.columns = self.image_width // self.frame_width
        self.rows = self.image_height // self.frame_height

    def get_frame(self, row: int, column: int) -> pygame.Surface:
        """
        recupere une seule frame de la feuille de sprite.
        retourne une nouvelle Surface Pygame contennat uniquement la frame demandée
        
        Exemple :
            get_frame(0, 0)
            
            signifie : 
            "donne-moi la frame située ligne 0, colonne 0"
            
            pour une sprite sheet Craftpix : 
            row = 0 -> direction down
            column = 0 -> premiere image de l'animation
        """
        self._check_frame_position(row, column)
        
        x = column * self.frame_width
        y = row * self.frame_height

        frame_rect = pygame.Rect(x, y, self.frame_width, self.frame_height)
        return self.image.subsurface(frame_rect).copy()


    def get_row_frames(self, row: int) -> list[pygame.Surface]:
        """
        recupere toutes les frames d'une ligne
        
        return une liste de surface pygame, chaque surface correspond à une frame de la ligne
        """
        self._check_row(row)
        
        frames = []

        for column in range(self.columns):
            frame = self.get_frame(row, column)
            frames.append(frame)

        return frames
    
    def get_direction_frames(self, direction: str) -> list[pygame.Surface]:
        """
        recupere toutes les frames correspondant à une direction
        
        cette methode evite de devoir retenir les numero de lignes
        
        au lieu d'ecrire :
            get_row_frames(0)
        
        on peut ecrire : 
            get_direction_frames("down")
        
        Directions acceptées : 
            "down"
            "left"
            "right"
            "up"
        return Une liste de frames pour la direction demandée
        """
        if direction not in self.DIRECTION_ROWS:
            raise ValueError(
                f"Direction inconnue : {direction}"
                f"Directions autorisées : {list(self.DIRECTION_ROWS.keys())}"
            )
        row = self.DIRECTION_ROWS[direction]
        return self.get_row_frames(row)
    
    def _check_frame_position(self, row: int, column: int) -> None:
        """
        Vérifie que la ligne et la colonne demandées existent vraiment.

        Cette méthode est interne à la classe.
        Elle évite les erreurs difficiles à comprendre si on demande une frame
        en dehors de l'image.
        """
        self._check_row(row)

        if column < 0 or column >= self.columns:
            raise IndexError(
                f"Colonne invalide : {column}. "
                f"La sprite sheet contient {self.columns} colonnes, "
                f"donc les colonnes valides vont de 0 à {self.columns - 1}."
            )

    def _check_row(self, row: int) -> None:
        """
        Vérifie que la ligne demandée existe vraiment.

        Cette méthode est interne à la classe.
        """
        if row < 0 or row >= self.rows:
            raise IndexError(
                f"Ligne invalide : {row}. "
                f"La sprite sheet contient {self.rows} lignes, "
                f"donc les lignes valides vont de 0 à {self.rows - 1}."
            )
        
        
        