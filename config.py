# CONFIG CONSTANTS
CONFIG = {
    'TILE_SIZE': 48,
    'MAP_W': 120,
    'MAP_H': 120,
    'DEVICE_PIXEL_RATIO': 1,
    'FIXED_STEP': 1 / 60,
    'MAX_ACCUM': 0.25,
    'MAX_FPS': 60,
    'DEBUG': True,
    'SKID_LAT_THRESHOLD': 0.8,
    'SKID_LIFE': 1.5,
    'PLAYER_DEFAULTS': {
        'engineForce': 0.14, 'maxSpeed': 9, 'boostSpeed': 14,
        'grip': 0.05, 'drag': 0.985, 'width': 28, 'height': 44,
        'nitrous': 100, 'gear': 0, 'wheelRotation': 0,
    },
    'NPC_COUNT': 50,
    'CAR_MODELS': {
        'sports': {'width': 28, 'height': 48, 'name': 'sports'},
        'sedan': {'width': 30, 'height': 52, 'name': 'sedan'},
        'truck': {'width': 32, 'height': 60, 'name': 'truck'},
        'police': {'width': 30, 'height': 52, 'name': 'police'},
    },
    'GEARS': [
        {'top_speed': 25}, {'top_speed': 45}, {'top_speed': 65},
        {'top_speed': 90}, {'top_speed': 120},
    ],
}
