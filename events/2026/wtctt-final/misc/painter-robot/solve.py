"""Follow a robot's pen commands and print the drawing with # characters.

Usage: python3 solve.py sample.txt
"""
import sys

MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


def draw(commands):
    """Return the set of (x, y) squares that still have ink at the end."""
    ink = set()
    pen = "UP"
    x = y = 0
    for command in commands:
        name, value = command.split()
        if name == "PEN":
            pen = value
            visited = {(x, y)}  # the current square counts before the robot moves
        else:
            step_x, step_y = MOVES[name]
            distance = int(value)
            visited = {(x + step_x * i, y + step_y * i) for i in range(1, distance + 1)}
            x += step_x * distance
            y += step_y * distance
        if pen == "DOWN":
            ink |= visited
        elif pen == "ERASE":
            ink -= visited
    return ink


def show(ink):
    columns = [x for x, _ in ink]
    rows = [y for _, y in ink]
    for y in range(min(rows), max(rows) + 1):
        line = ("#" if (x, y) in ink else " " for x in range(min(columns), max(columns) + 1))
        print("".join(line).rstrip())


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        show(draw(file))
