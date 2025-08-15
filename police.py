import pygame
import random
import math
from config import CONFIG
from vehicle import Vehicle

class PoliceSystem:
    def __init__(self, all_entities, player, graph):
        self.all_entities = all_entities
        self.player = player
        self.graph = graph
        self.active_police = []
        self.max_police = 5
        self.spawn_timer = 0.0

    def update(self, dt):
        # Clean up destroyed or distant police
        self.active_police = [p for p in self.active_police if p in self.all_entities] # and p.health > 0

        if self.player.wanted > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0 and len(self.active_police) < self.player.wanted and len(self.active_police) < self.max_police:
                self._spawn_police()
                # Spawn faster at higher wanted levels
                self.spawn_timer = 10 - self.player.wanted

    def _spawn_police(self):
        """Spawns a police car near the player but off-screen."""
        spawn_angle = random.random() * math.pi * 2
        spawn_dist = 800 # pixels away from player

        spawn_pos_x = self.player.pos.x + math.cos(spawn_angle) * spawn_dist
        spawn_pos_y = self.player.pos.y + math.sin(spawn_angle) * spawn_dist

        start_node_idx = self.graph.nearest_road_index(spawn_pos_x, spawn_pos_y)
        if start_node_idx == -1:
            print("Warning: Could not find a road tile to spawn police.")
            return

        start_pos = self.graph.nodes[start_node_idx]

        police_car = Vehicle(
            x=start_pos[0],
            y=start_pos[1],
            model_name='police',
            color='black', # color is not really used for police car
            is_police=True
        )

        # Police are faster
        police_car.max_speed *= 1.3
        police_car.engine_force *= 1.2

        self.all_entities.append(police_car)
        self.active_police.append(police_car)
        print("Police spawned!")
