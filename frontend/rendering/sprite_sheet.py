import pygame


class SpriteSheet:
    def __init__(self, image_path, rows, columns):
        self.image = pygame.image.load(image_path).convert_alpha()
        self.rows = rows
        self.columns = columns

        self.frame_width = self.image.get_width() // columns
        self.frame_height = self.image.get_height() // rows

    def get_frame(self, row, column):
        x = column * self.frame_width
        y = row * self.frame_height

        rect = pygame.Rect(x, y, self.frame_width, self.frame_height)
        frame = self.image.subsurface(rect).copy()

        return frame

    def get_row_frames(self, row):
        frames = []

        for column in range(self.columns):
            frame = self.get_frame(row, column)
            frames.append(frame)

        return frames