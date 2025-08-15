import random
from config import CONFIG

class Map:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        # Using a 1D list for tiles, similar to the JS Uint8Array
        self.tiles = [0] * (width * height)

    def tile_at(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.tiles[y * self.w + x]
        return -1 # Return -1 for out of bounds

    def set_tile(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.tiles[y * self.w + x] = v

    def generate_map(self):
        road_interval = 10  # every 10 tiles create a 4-tile road

        # Default to grass
        for y in range(self.h):
            for x in range(self.w):
                self.set_tile(x, y, 0) # 0 = grass

        # Create roads
        for y in range(self.h):
            for x in range(self.w):
                if (x % road_interval < 4 or y % road_interval < 4):
                    self.set_tile(x, y, 1) # 1 = road

        # Create buildings
        for y in range(2, self.h - 2):
            for x in range(2, self.w - 2):
                if self.tile_at(x, y) != 1 and random.random() < 0.4:
                    self.set_tile(x, y, 2) # 2 = building

        # Create a central park area
        park_start_x, park_start_y = 40, 40
        park_end_x, park_end_y = 80, 80
        for y in range(park_start_y, park_end_y):
            for x in range(park_start_x, park_end_x):
                # 3 = dirt path
                self.set_tile(x, y, 3 if random.random() < 0.2 else 0)
                # Tree spawning will be handled separately

        # Note: Tree spawning logic from JS is omitted here
        # as it deals with PROPS, not the tile data itself.
        # We will handle that when we implement props.
        print("Map generated.")
