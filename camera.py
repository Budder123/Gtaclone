import pygame
import random
from config import CONFIG
import utils

class Camera:
    def __init__(self, screen_width, screen_height):
        self.x = (CONFIG['MAP_W'] * CONFIG['TILE_SIZE']) / 2
        self.y = (CONFIG['MAP_H'] * CONFIG['TILE_SIZE']) / 2
        self.zoom = 1.0
        self.shake = 0.0
        self._offset_x = 0.0
        self._offset_y = 0.0
        self.screen_width = screen_width
        self.screen_height = screen_height

    def get_view_pos(self):
        """Returns the top-left corner of the camera's view in world coordinates."""
        # Apply shake
        shake_x = (random.random() - 0.5) * self.shake if self.shake > 0 else 0
        shake_y = (random.random() - 0.5) * self.shake if self.shake > 0 else 0

        # The center of the camera's view
        center_x = self.x + shake_x
        center_y = self.y + shake_y

        # The size of the view in world pixels, adjusted for zoom
        view_width = self.screen_width / self.zoom
        view_height = self.screen_height / self.zoom

        # Top-left corner
        return pygame.math.Vector2(center_x - view_width / 2, center_y - view_height / 2)

    def follow(self, target_pos):
        """Smoothly follow a target position vector."""
        # Camera smoothing follow from JS:
        # Camera.x += (p.x - Camera.x) * 0.12;
        # Camera.y += (p.y - Camera.y) * 0.12;
        self.x = utils.lerp(self.x, target_pos.x, 0.12)
        self.y = utils.lerp(self.y, target_pos.y, 0.12)

    def world_to_screen(self, world_x, world_y):
        """Converts world coordinates to screen coordinates."""
        # The center of the screen is where the camera is pointed.
        # 1. Get position relative to camera's center
        relative_x = world_x - self.x
        relative_y = world_y - self.y

        # 2. Apply zoom
        zoomed_x = relative_x * self.zoom
        zoomed_y = relative_y * self.zoom

        # 3. Translate to screen coordinates (origin is top-left)
        screen_x = zoomed_x + self.screen_width / 2
        screen_y = zoomed_y + self.screen_height / 2

        return pygame.math.Vector2(screen_x, screen_y)

    def apply(self, surface):
        """
        Applies the camera transformation to a surface.
        This is a common Pygame technique, but it can be tricky with zoom.
        An alternative is to calculate screen coordinates for everything, which is what I'll do.
        This method can be a placeholder or used for a full-surface transform if needed.
        """
        pass

    def update_polish(self, player_velocity):
        """Port of cameraPolish from JS"""
        speed = player_velocity.length()
        target_zoom = 1.0 + min(0.6, speed * 0.05)
        self.zoom = utils.lerp(self.zoom, target_zoom, 0.04)

        self.shake *= 0.9
        if self.shake < 0.1:
            self.shake = 0

        # Apply shake offset
        if self.shake > 0:
            self._offset_x = (random.random() - 0.5) * self.shake
            self._offset_y = (random.random() - 0.5) * self.shake
        else:
            self._offset_x = 0
            self._offset_y = 0

    def get_transformed_pos(self):
        """Get camera position including shake"""
        return pygame.math.Vector2(self.x + self._offset_x, self.y + self._offset_y)
