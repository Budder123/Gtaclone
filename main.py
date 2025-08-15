import pygame
import sys
import random
import math
from map import Map
from camera import Camera
from vehicle import Vehicle
import utils
from config import CONFIG
import pathfinding
from ui import UI
from police import PoliceSystem

# 12 — Swept AABB tile collision resolution
def resolve_tile_collision(entity, game_map):
    # This is a simplified version of the JS swept AABB.
    # A full swept implementation is complex. This will be a basic position correction.

    half_w = entity.width / 2
    half_h = entity.height / 2

    # Get tile range to check around the entity
    tile_x = int(entity.pos.x / CONFIG['TILE_SIZE'])
    tile_y = int(entity.pos.y / CONFIG['TILE_SIZE'])

    for y in range(tile_y - 1, tile_y + 2):
        for x in range(tile_x - 1, tile_x + 2):
            if game_map.tile_at(x, y) == 2: # Building
                tile_rect = pygame.Rect(
                    x * CONFIG['TILE_SIZE'],
                    y * CONFIG['TILE_SIZE'],
                    CONFIG['TILE_SIZE'],
                    CONFIG['TILE_SIZE']
                )

                # Use a simple AABB check for now
                entity_rect = pygame.Rect(
                    entity.pos.x - half_w, entity.pos.y - half_h,
                    entity.width, entity.height
                )

                if entity_rect.colliderect(tile_rect):
                    # Collision detected, push the entity out
                    delta_x = entity.pos.x - tile_rect.centerx
                    delta_y = entity.pos.y - tile_rect.centery

                    # Figure out which side has less overlap
                    overlap_x = (half_w + CONFIG['TILE_SIZE'] / 2) - abs(delta_x)
                    overlap_y = (half_h + CONFIG['TILE_SIZE'] / 2) - abs(delta_y)

                    if overlap_x > 0 and overlap_y > 0:
                        # Impact
                        impact_speed = entity.vel.length()
                        # camera.shake += min(10, impact_speed * 2) # Add camera shake later

                        if overlap_x < overlap_y:
                            # Push out horizontally
                            if delta_x > 0:
                                entity.pos.x += overlap_x
                            else:
                                entity.pos.x -= overlap_x
                            entity.vel.x *= -0.4 # Reverse velocity
                        else:
                            # Push out vertically
                            if delta_y > 0:
                                entity.pos.y += overlap_y
                            else:
                                entity.pos.y -= overlap_y
                            entity.vel.y *= -0.4 # Reverse velocity

                        entity.angular_vel *= 0.5


def update_and_draw_particles(screen, camera, particles, dt):
    for i in range(len(particles) - 1, -1, -1):
        p = particles[i]
        p['pos'] += p['vel']
        p['life'] -= dt
        if p['life'] <= 0:
            particles.pop(i)
        else:
            alpha = p['life'] / p['max_life']
            screen_pos = camera.world_to_screen(p['pos'].x, p['pos'].y)
            size = 4 * camera.zoom

            p_surface = pygame.Surface((size, size), pygame.SRCALPHA)
            p_surface.fill((p['color'][0], p['color'][1], p['color'][2], int(255 * alpha)))
            screen.blit(p_surface, (screen_pos.x - size/2, screen_pos.y - size/2))

def update_and_draw_skids(screen, camera, skids, dt):
    for i in range(len(skids) - 1, -1, -1):
        skid = skids[i]
        skid['life'] -= dt
        if skid['life'] <= 0:
            skids.pop(i)
        else:
            # Draw skid
            alpha = skid['life'] / CONFIG['SKID_LIFE']

            # Simple rect for now
            # To be more authentic, could use a small surface and rotate it
            screen_pos = camera.world_to_screen(skid['pos'].x, skid['pos'].y)

            # Create a semi-transparent surface
            skid_surface = pygame.Surface((4 * camera.zoom, 2 * camera.zoom), pygame.SRCALPHA)
            skid_surface.fill((15, 15, 15, int(255 * 0.6 * alpha)))

            screen.blit(skid_surface, (screen_pos.x - 2, screen_pos.y - 1))


def draw_tiles(screen, game_map, camera):
    tsize = CONFIG['TILE_SIZE']
    cam_pos = camera.get_transformed_pos()
    half_w = (camera.screen_width / 2) / camera.zoom
    half_h = (camera.screen_height / 2) / camera.zoom
    cam_left = cam_pos.x - half_w
    cam_top = cam_pos.y - half_h
    start_x = max(0, int(cam_left / tsize) - 1)
    start_y = max(0, int(cam_top / tsize) - 1)
    end_x = min(game_map.w - 1, int((cam_pos.x + half_w) / tsize) + 1)
    end_y = min(game_map.h - 1, int((cam_pos.y + half_h) / tsize) + 1)

    for y in range(start_y, end_y + 1):
        for x in range(start_x, end_x + 1):
            t = game_map.tile_at(x, y)
            world_x, world_y = x * tsize, y * tsize
            screen_pos = camera.world_to_screen(world_x, world_y)
            zoomed_tsize = tsize * camera.zoom + 1 # Add 1 to avoid gaps

            colors = {
                0: (85, 170, 85), 1: (102, 102, 102),
                2: (130, 130, 130), 3: (168, 144, 120)
            }
            color = colors.get(t, (0,0,0))
            pygame.draw.rect(screen, color, (screen_pos.x, screen_pos.y, zoomed_tsize, zoomed_tsize))

            if t == 2:
                h = (x * 13 + y * 137) % 100 / 100.0
                base_gray = 130
                gray = base_gray + h * 40
                top_color = (gray, gray, gray)
                side_color = (gray - 25, gray - 25, gray - 25)
                zoomed_offset_x = -3 * camera.zoom
                zoomed_offset_y = -6 * camera.zoom
                pygame.draw.rect(screen, side_color, (screen_pos.x, screen_pos.y, zoomed_tsize, zoomed_tsize))
                pygame.draw.rect(screen, top_color, (screen_pos.x + zoomed_offset_x, screen_pos.y + zoomed_offset_y, zoomed_tsize, zoomed_tsize))

def spawn_particle(particles, vehicle):
    """Spawns a boost particle behind the vehicle."""
    life = 0.3 + random.random() * 0.4
    speed = 1 + random.random() * 2

    # Get vector pointing out the back of the car
    back_vec = utils.angle_to_vec(vehicle.angle).rotate(180)

    # Add some randomness to the angle
    angle_offset = (random.random() - 0.5) * 0.6
    vel_angle = math.atan2(back_vec.y, back_vec.x) + angle_offset
    vel = pygame.math.Vector2(math.cos(vel_angle), math.sin(vel_angle)) * speed

    # Position at the back of the car
    back_offset = back_vec * (vehicle.height / 2)
    pos = vehicle.pos + back_offset

    particles.append({
        'pos': pos, 'vel': vel, 'life': life,
        'max_life': life, 'color': (100, 180, 255)
    })

def main():
    pygame.init()
    screen_width = 1280
    screen_height = 720
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("GTA-1 Clone")
    clock = pygame.time.Clock()

    game_map = Map(CONFIG['MAP_W'], CONFIG['MAP_H'])
    game_map.generate_map()

    graph = pathfinding.Graph(game_map)
    camera = Camera(screen_width, screen_height)
    ui = UI()

    # --- Entity Management ---
    entities = []
    player = Vehicle(
        (CONFIG['MAP_W'] * CONFIG['TILE_SIZE']) / 2,
        (CONFIG['MAP_H'] * CONFIG['TILE_SIZE']) / 2
    )
    entities.append(player)

    # Spawn NPCs
    npc_colors = ['#c23b22', '#ffc107', '#3f51b5', '#4caf50', '#9c27b0', '#e91e63']
    model_names = [name for name in CONFIG['CAR_MODELS'] if name not in ['sports', 'police']]

    for _ in range(CONFIG['NPC_COUNT']):
        node_idx = graph.random_road_index()
        node_pos = graph.nodes[node_idx]
        if node_pos:
            model_name = random.choice(model_names)
            color = random.choice(npc_colors)
            npc = Vehicle(node_pos[0], node_pos[1], model_name=model_name, color=color)
            entities.append(npc)

    # --- Systems ---
    police_system = PoliceSystem(entities, player, graph)

    # --- Game State Lists ---
    skid_marks = []
    particles = []

    last_time = pygame.time.get_ticks() / 1000.0
    accum = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    player.wanted = min(5, player.wanted + 1)
                    print(f"Wanted level: {player.wanted}")

        now = pygame.time.get_ticks() / 1000.0
        dt = now - last_time
        last_time = now

        if dt > 0.5: dt = 0.5
        accum += min(dt, CONFIG['MAX_ACCUM'])

        keys = pygame.key.get_pressed()
        p_acc = 1 if keys[pygame.K_w] or keys[pygame.K_UP] else 0
        p_brk = 1 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0
        p_steer = (1 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0) - \
                  (1 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0)
        p_hand = keys[pygame.K_SPACE]
        p_boost = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        police_system.update(dt)

        while accum >= CONFIG['FIXED_STEP']:
            step = CONFIG['FIXED_STEP']

            for i, entity in enumerate(entities):
                if i == 0: # Player
                    entity.physics_step(p_acc, p_brk, p_steer, p_hand, p_boost, step)
                    if entity.detect_skid():
                        skid_marks.append({'pos': entity.pos.copy(), 'life': CONFIG['SKID_LIFE']})
                    if entity.is_boosting:
                        spawn_particle(particles, entity)
                        camera.shake += 1
                else: # NPC
                    dist_to_player = player.pos.distance_to(entity.pos)
                    if dist_to_player < 800:
                        target = player.pos if entity.is_police else None
                        npc_acc, npc_brk, npc_steer = entity.ai_step(graph, target_pos=target)
                        entity.physics_step(npc_acc, npc_brk, npc_steer, False, False, step)

                resolve_tile_collision(entity, game_map)
            accum -= step

        camera.follow(player.pos)
        camera.update_polish(player.vel)

        screen.fill((0, 0, 0))
        draw_tiles(screen, game_map, camera)
        update_and_draw_skids(screen, camera, skid_marks, dt)
        update_and_draw_particles(screen, camera, particles, dt)

        for entity in entities[1:]:
            entity.draw(screen, camera)
        player.draw(screen, camera)

        ui.draw_debug_info(screen, player, clock)
        ui.draw_boost_bar(screen, player)
        ui.draw_speedometer(screen, player)

        pygame.display.flip()
        clock.tick(CONFIG['MAX_FPS'])

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
