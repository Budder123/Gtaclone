import heapq
import random
from config import CONFIG
import utils

class Graph:
    def __init__(self, game_map):
        self.nodes = []
        self.neighbors = {}
        self._build_lane_graph(game_map)

    def _build_lane_graph(self, game_map):
        """
        Creates a graph of nodes for all road tiles.
        Ported from buildLaneGraph in the JS code.
        """
        w, h = game_map.w, game_map.h
        self.nodes = [None] * (w * h)
        self.neighbors = [[] for _ in range(w * h)]

        for y in range(h):
            for x in range(w):
                idx = y * w + x
                if game_map.tile_at(x, y) == 1: # Road tile
                    self.nodes[idx] = (
                        x * CONFIG['TILE_SIZE'] + CONFIG['TILE_SIZE'] / 2,
                        y * CONFIG['TILE_SIZE'] + CONFIG['TILE_SIZE'] / 2
                    )

        for y in range(h):
            for x in range(w):
                idx = y * w + x
                if self.nodes[idx] is None:
                    continue

                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        n_idx = ny * w + nx
                        if self.nodes[n_idx] is not None:
                            self.neighbors[idx].append(n_idx)
        print("Pathfinding graph built.")

    def nearest_road_index(self, world_x, world_y):
        tile_x = int(world_x / CONFIG['TILE_SIZE'])
        tile_y = int(world_y / CONFIG['TILE_SIZE'])
        best_idx = -1
        best_dist_sq = float('inf')

        # Search in a 5x5 tile area
        for y in range(tile_y - 2, tile_y + 3):
            for x in range(tile_x - 2, tile_x + 3):
                if 0 <= x < CONFIG['MAP_W'] and 0 <= y < CONFIG['MAP_H']:
                    idx = y * CONFIG['MAP_W'] + x
                    if self.nodes[idx]:
                        node_pos = self.nodes[idx]
                        dist_sq = (world_x - node_pos[0])**2 + (world_y - node_pos[1])**2
                        if dist_sq < best_dist_sq:
                            best_dist_sq = dist_sq
                            best_idx = idx

        return best_idx if best_idx != -1 else self.random_road_index()

    def random_road_index(self):
        idx = -1
        while idx == -1 or self.nodes[idx] is None:
            idx = random.randint(0, len(self.nodes) - 1)
        return idx

def heuristic(a_pos, b_pos):
    return ((a_pos[0] - b_pos[0]) ** 2 + (a_pos[1] - b_pos[1]) ** 2) ** 0.5

def astar(graph, start_idx, goal_idx):
    """
    Finds the shortest path between two nodes using the A* algorithm.
    Ported from the JS astar function.
    """
    if start_idx == goal_idx or graph.nodes[start_idx] is None or graph.nodes[goal_idx] is None:
        return [start_idx]

    # (f_score, g_score, index)
    open_set = [(0, 0, start_idx)]
    came_from = {start_idx: None}
    g_score = {start_idx: 0}

    while open_set:
        _, current_g, current_idx = heapq.heappop(open_set)

        if current_idx == goal_idx:
            path = []
            while current_idx is not None:
                path.append(current_idx)
                current_idx = came_from[current_idx]
            return path[::-1]

        for nb_idx in graph.neighbors[current_idx]:
            tentative_g = current_g + heuristic(graph.nodes[current_idx], graph.nodes[nb_idx])

            if nb_idx not in g_score or tentative_g < g_score[nb_idx]:
                g_score[nb_idx] = tentative_g
                f_score = tentative_g + heuristic(graph.nodes[nb_idx], graph.nodes[goal_idx])
                heapq.heappush(open_set, (f_score, tentative_g, nb_idx))
                came_from[nb_idx] = current_idx

    return None # No path found
