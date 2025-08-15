import random
import pygame
import math
import utils
from config import CONFIG
import pathfinding

class Vehicle:
    def __init__(self, x, y, model_name='sports', color='dodgerblue', is_police=False):
        self.model_name = model_name
        self.is_police = is_police
        model = CONFIG['CAR_MODELS'].get(self.model_name, CONFIG['CAR_MODELS']['sedan'])
        player_defaults = CONFIG['PLAYER_DEFAULTS']

        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.angle = 0.0
        self.angular_vel = 0.0

        # Gameplay state
        self.wanted = 0

        # AI state
        self.path = None
        self.path_index = 0

        self.width = model['width']
        self.height = model['height']

        # Physics properties from config
        self.engine_force = player_defaults['engineForce']
        self.max_speed = player_defaults['maxSpeed'] * (0.7 + random.random() * 0.2) # Add variability
        self.boost_speed = player_defaults['boostSpeed']
        self.grip = player_defaults['grip'] * (0.9 + random.random() * 0.2) # Add variability
        self.drag = player_defaults['drag']

        self.color = color
        self.handbrake = False
        self.is_boosting = False
        self.nitrous = player_defaults['nitrous']

        # For animation/sound
        self.wheel_rotation = 0
        self.was_accelerating = False

    def detect_skid(self):
        """
        Checks if the vehicle is skidding and should leave a mark.
        Returns True if a skid mark should be created.
        """
        forward_vec = utils.angle_to_vec(self.angle)
        if self.vel.length() > 0:
            side_vel = self.vel - self.vel.project(forward_vec)
            lat_speed = side_vel.length()

            speed = self.vel.length()
            if lat_speed > CONFIG['SKID_LAT_THRESHOLD'] and speed > 0.6:
                return True
        return False

    def ai_step(self, graph):
        """
        Controls the vehicle based on AI logic (pathfinding).
        Returns (acc, brk, steer_input) for the physics_step.
        """
        if self.path is None or self.path_index >= len(self.path):
            start_idx = graph.nearest_road_index(self.pos.x, self.pos.y)
            target_idx = graph.random_road_index()
            self.path = pathfinding.astar(graph, start_idx, target_idx)
            self.path_index = 1 if self.path and len(self.path) > 1 else 0
            if self.path is None: return 0, 0, 0 # No path found

        if not self.path or self.path_index >= len(self.path):
            return 0, 0, 0 # Still no path, do nothing

        # Get target node position
        node_idx = self.path[self.path_index]
        target_pos = pygame.math.Vector2(graph.nodes[node_idx])

        dist_to_target = self.pos.distance_to(target_pos)

        # Simple seek behavior
        # Vector from car to target
        to_target = target_pos - self.pos
        desired_angle = math.atan2(to_target.x, -to_target.y) # Match game's angle system

        # Angle difference
        angle_diff = desired_angle - self.angle
        while angle_diff > math.pi: angle_diff -= math.pi * 2
        while angle_diff < -math.pi: angle_diff += math.pi * 2

        steer = utils.clamp(angle_diff * 4, -1, 1)

        # Throttle control
        throttle = 1.0 if dist_to_target > CONFIG['TILE_SIZE'] * 2 else utils.lerp(0.5, 1, dist_to_target / (CONFIG['TILE_SIZE'] * 2))
        brake = 1.0 if dist_to_target < 10 else 0

        # Advance to next path node
        if dist_to_target < CONFIG['TILE_SIZE'] * 0.8:
            self.path_index += 1

        return throttle, brake, steer

    def physics_step(self, acc, brk, steer_input, hand, boost, dt):
        self.handbrake = hand

        # Get forward vector
        forward_vec = utils.angle_to_vec(self.angle)

        # Determine boost state
        self.is_boosting = boost and self.nitrous > 0

        # Apply engine/brake force
        drive = (acc - brk) * self.engine_force
        self.vel += forward_vec * drive

        # Apply base drag
        self.vel *= self.drag

        # Decompose velocity into forward and sideways components
        v_forward_scalar = self.vel.dot(forward_vec)
        forward_vel = forward_vec * v_forward_scalar
        side_vel = self.vel - forward_vel

        # Invert steering when reversing
        if v_forward_scalar < -0.1:
            steer_input = -steer_input

        # Apply lateral grip
        is_drifting = hand
        is_reversing = v_forward_scalar < -0.1
        lateral_retention = 0.7 if is_drifting else (0.7 if is_reversing else self.grip)
        self.vel = forward_vel + side_vel * lateral_retention

        # Apply steering force to rotation
        speed = self.vel.length()
        steer_strength = (0.03 + min(0.07, speed * 0.008)) if is_drifting else 0.015
        steer_force = steer_input * steer_strength * (1 + min(1.5, speed * 0.06))
        self.angular_vel += steer_force * 0.75
        self.angular_vel *= 0.84
        self.angle += self.angular_vel

        # Animate wheels
        self.wheel_rotation += v_forward_scalar * 0.1

        # Apply steering impulse (for drifting)
        if abs(steer_input) > 0.001:
            side_impulse = steer_input * (0.025 if is_drifting else 0)
            # Side impulse should be perpendicular to forward vector
            side_vec = forward_vec.rotate(90)
            self.vel += side_vec * side_impulse

        # Apply boost force or regenerate nitrous
        if self.is_boosting:
            boost_force = 0.3
            self.vel += forward_vec * boost_force
            self.nitrous = max(0, self.nitrous - 0.4)
            # Camera shake will be handled in main loop
        elif speed > self.max_speed * 0.95:
            self.nitrous = min(100, self.nitrous + 0.1)

        # Apply speed limiter
        current_max_speed = self.boost_speed if self.is_boosting else self.max_speed
        cur_speed = self.vel.length()
        if cur_speed > current_max_speed:
            self.vel.scale_to_length(current_max_speed)

        # Integrate position
        self.pos += self.vel

        # Collision will be handled outside this physics step,
        # as it needs access to the map data.

    def _draw_sedan(self, surface, w, h):
        pygame.draw.rect(surface, self.color, (0, 0, w, h))
        # Roof
        pygame.draw.rect(surface, (0,0,0, 75), (w*0.1, h*0.1, w*0.8, h*0.8))
        # Windshield
        pygame.draw.rect(surface, (100, 150, 200, 150), (w*0.15, h*0.15, w*0.7, h*0.3))

    def _draw_sports_car(self, surface, w, h):
        # Body
        body_points = [
            (0, h * 0.2), (w/2, 0), (w, h * 0.2),
            (w, h * 0.8), (w/2, h), (0, h * 0.8)
        ]
        pygame.draw.polygon(surface, self.color, body_points)
        # Roof
        pygame.draw.rect(surface, (0,0,0, 100), (w*0.1, h*0.25, w*0.8, h*0.5))
        # Spoiler
        pygame.draw.rect(surface, (20,20,20), (0, h*0.9, w, h*0.1))

    def _draw_truck(self, surface, w, h):
        # Cab
        pygame.draw.rect(surface, self.color, (0, 0, w, h * 0.45))
        # Window
        pygame.draw.rect(surface, (100, 150, 200, 150), (w*0.1, h*0.05, w*0.8, h*0.2))
        # Bed
        pygame.draw.rect(surface, (119, 119, 119), (0, h * 0.45, w, h * 0.55))
        # Bed inner shadow
        pygame.draw.rect(surface, (0,0,0, 50), (w*0.05, h*0.5, w*0.9, h*0.45))

    def _draw_police_car(self, surface, w, h):
        # Base is a white sedan
        original_color = self.color
        self.color = (221, 221, 221) # #ddd
        self._draw_sedan(surface, w, h)
        self.color = original_color

        # Light bar
        light_bar_y = h * 0.1
        pygame.draw.rect(surface, (34, 34, 34), (w*0.15, light_bar_y - 2, w*0.7, 6))

        time = pygame.time.get_ticks() / 200
        is_left_on = int(time) % 2 == 0

        # Left light (red)
        if is_left_on:
            pygame.draw.rect(surface, (255, 0, 0), (w*0.18, light_bar_y - 1, w*0.3, 4))
        else:
            pygame.draw.rect(surface, (100, 0, 0, 128), (w*0.18, light_bar_y - 1, w*0.3, 4))

        # Right light (blue)
        if not is_left_on:
            pygame.draw.rect(surface, (85, 85, 255), (w*0.52, light_bar_y - 1, w*0.3, 4))
        else:
            pygame.draw.rect(surface, (0, 0, 100, 128), (w*0.52, light_bar_y - 1, w*0.3, 4))

    def draw(self, screen, camera):
        """Draws the vehicle with model-specific details."""
        screen_pos = camera.world_to_screen(self.pos.x, self.pos.y)
        w, h = self.width * camera.zoom, self.height * camera.zoom

        sprite = pygame.Surface((w, h), pygame.SRCALPHA)

        # Dispatch to model-specific drawing function
        if self.model_name == 'police':
            self._draw_police_car(sprite, w, h)
        elif self.model_name == 'sports':
            self._draw_sports_car(sprite, w, h)
        elif self.model_name == 'truck':
            self._draw_truck(sprite, w, h)
        else: # Default to sedan
            self._draw_sedan(sprite, w, h)

        # Calculate slip angle for visual effect
        slip = 0
        if self.vel.length() > 0.2:
            vel_angle = math.atan2(self.vel.x, -self.vel.y)
            d = vel_angle - self.angle
            while d > math.pi: d -= math.pi * 2
            while d < -math.pi: d += math.pi * 2
            slip = d * 0.6

        draw_angle_rad = self.angle + slip
        draw_angle_deg = -math.degrees(draw_angle_rad) # Pygame rotates CCW

        # Rotate and blit the final sprite
        rotated_sprite = pygame.transform.rotate(sprite, draw_angle_deg)
        new_rect = rotated_sprite.get_rect(center = screen_pos)
        screen.blit(rotated_sprite, new_rect.topleft)
