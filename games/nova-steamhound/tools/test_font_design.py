import struct, subprocess

PALETTE = [
  (0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120),
  (84, 85, 237), (125, 118, 252), (212, 82, 77), (66, 235, 245),
  (252, 85, 84), (255, 121, 120), (212, 193, 77), (230, 206, 128),
  (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255)
]

def make_letter_S(w=32, h=38):
    grid = [[0]*w for _ in range(h)]
    # Top bar (y=0..7)
    for y in range(0, 8):
        for x in range(4, w - 2):
            grid[y][x] = 1
    # Chamfer top-left and top-right
    for y in range(4):
        for x in range(4 - y): grid[y][x] = 0
        for x in range(w - 2 - y, w): grid[y][x] = 0
    # Left upper stem (y=8..18, x=0..7)
    for y in range(4, 19):
        for x in range(0, 8): grid[y][x] = 1
    # Middle bar (y=15..22, x=0..w-2)
    for y in range(15, 23):
        for x in range(2, w - 2): grid[y][x] = 1
    # Right lower stem (y=19..33, x=w-8..w)
    for y in range(19, 34):
        for x in range(w - 8, w): grid[y][x] = 1
    # Bottom bar (y=30..37, x=2..w-4)
    for y in range(30, 38):
        for x in range(2, w - 4): grid[y][x] = 1
    # Chamfer bottom-left and bottom-right
    for y in range(34, 38):
        dy = y - 34
        for x in range(4 - dy): grid[y][x] = 0
        for x in range(w - 4 + dy, w): grid[y][x] = 0
    return grid

print("Script syntax OK")
