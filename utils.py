import math
import pygame

def clamp(v, a, b):
    return max(a, min(b, v))

def lerp(a, b, t):
    return a + (b - a) * t

def length(v):
    return v.length()

def normalize(v):
    if v.length() == 0:
        return pygame.math.Vector2(0, 0)
    return v.normalize()

def angle_to_vec(a):
    # Angle in radians -> forward vector
    # JS: [Math.sin(a), -Math.cos(a)]
    # Pygame's Vector2.from_polar expects (length, angle_degrees)
    # The JS implementation is a bit unusual, it seems to be rotated.
    # Standard math: x = cos(a), y = sin(a)
    # The JS one has sin for x and -cos for y. Let's replicate it.
    return pygame.math.Vector2(math.sin(a), -math.cos(a))

def vec_to_angle(v):
    # JS: Math.atan2(y, x)
    # This seems to be mixing up x and y for standard atan2(y, x)
    # Let's stick to the JS implementation's apparent intent.
    # Wait, `Math.atan2(y, x)` is the standard form. The JS comment might be confusing.
    # Let's assume standard `atan2(y,x)`.
    if v.y == 0 and v.x == 0:
        return 0
    return math.atan2(v.y, v.x)

def snap_zero(v, eps=1e-3):
    return 0 if abs(v) < eps else v
