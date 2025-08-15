import pygame
import math
from config import CONFIG

class UI:
    def __init__(self):
        try:
            self.font = pygame.font.Font(None, 24) # Default font, size 24
            self.mono_font = pygame.font.SysFont('monospace', 18)
        except Exception as e:
            print(f"Could not load font: {e}")
            self.font = None
            self.mono_font = None

    def draw_debug_info(self, screen, player, clock):
        if not CONFIG['DEBUG'] or not self.mono_font:
            return

        fps = clock.get_fps()
        speed = player.vel.length()
        tile_x = int(player.pos.x / CONFIG['TILE_SIZE'])
        tile_y = int(player.pos.y / CONFIG['TILE_SIZE'])

        lines = [
            f"FPS: {fps:.1f}",
            f"Pos: {player.pos.x:.1f}, {player.pos.y:.1f}",
            f"Tile: {tile_x}, {tile_y}",
            f"Speed: {speed:.2f}",
            f"Angle: {player.angle:.2f}",
            f"Nitrous: {player.nitrous:.1f}"
        ]

        # Create a semi-transparent background
        bg_surface = pygame.Surface((220, len(lines) * 22 + 10), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, 180))
        screen.blit(bg_surface, (10, 10))

        for i, line in enumerate(lines):
            text_surface = self.mono_font.render(line, True, (255, 255, 255))
            screen.blit(text_surface, (15, 15 + i * 22))

    def draw_boost_bar(self, screen, player):
        if not self.font: return

        bar_x = screen.get_width() - 170
        bar_y = screen.get_height() - 40
        num_pips = 10
        pip_width = 12
        pip_height = 20
        pip_gap = 3
        nitrous_percent = (player.nitrous or 0) / 100
        pips_to_draw = int(nitrous_percent * num_pips)

        glow = 0
        if player.nitrous >= 100:
            glow = (pygame.math.clamp(math.sin(pygame.time.get_ticks() / 150), 0, 1))

        for i in range(num_pips):
            pip_x = bar_x + i * (pip_width + pip_gap)
            # Background
            pygame.draw.rect(screen, (255, 255, 255, 25), (pip_x, bar_y, pip_width, pip_height))

            if i < pips_to_draw:
                # Foreground color with glow
                color = (0, 200 + 55 * glow, 255)
                pygame.draw.rect(screen, color, (pip_x, bar_y, pip_width, pip_height))

            # Border
            border_color = (255, 255, 255, 50 + 150 * glow)
            pygame.draw.rect(screen, border_color, (pip_x, bar_y, pip_width, pip_height), 1)

    def draw_speedometer(self, screen, player):
        if not self.font: return

        speed = player.vel.length()
        mph = speed * 12 # Conversion factor from JS
        max_mph = CONFIG['GEARS'][-1]['top_speed']
        speed_pct = pygame.math.clamp(mph / max_mph, 0, 1)

        gauge_x = screen.get_width() - 90
        gauge_y = screen.get_height() - 90
        radius = 70
        start_angle = 0.75 * math.pi
        end_angle = 2.25 * math.pi
        angle_range = end_angle - start_angle

        # Background Arc
        pygame.draw.arc(screen, (255, 255, 255, 75), (gauge_x - radius, gauge_y - radius, radius*2, radius*2), start_angle, end_angle, 10)

        # Danger Zone
        danger_start = start_angle + angle_range * 0.8
        pygame.draw.arc(screen, (255, 0, 0, 128), (gauge_x - radius, gauge_y - radius, radius*2, radius*2), danger_start, end_angle, 12)

        # Needle
        needle_angle = start_angle + angle_range * speed_pct
        needle_end_x = gauge_x + (radius - 10) * math.cos(needle_angle)
        needle_end_y = gauge_y + (radius - 10) * math.sin(needle_angle)
        pygame.draw.line(screen, (255, 0, 0), (gauge_x, gauge_y), (needle_end_x, needle_end_y), 4)

        # Center hub
        pygame.draw.circle(screen, (50, 50, 50), (gauge_x, gauge_y), 10)

        # MPH Text
        mph_text = self.font.render(str(int(mph)), True, (255, 255, 255))
        text_rect = mph_text.get_rect(center=(gauge_x, gauge_y + 40))
        screen.blit(mph_text, text_rect)

        mph_label = self.mono_font.render("MPH", True, (255, 255, 255))
        label_rect = mph_label.get_rect(center=(gauge_x, gauge_y + 55))
        screen.blit(mph_label, label_rect)
