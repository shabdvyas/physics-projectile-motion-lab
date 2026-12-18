"""Physics projectile-motion lab.

Computes range, maximum height and flight time for a projectile, plots
the trajectory as ASCII, compares launch angles, and optionally adds
quadratic air drag with a small numerical integration.
"""
import math
from dataclasses import dataclass

G = 9.81


@dataclass
class ProjectileResult:
    speed: float
    angle_deg: float
    range_m: float
    max_height_m: float
    flight_time_s: float
    trajectory: list


def analyse(speed, angle_deg, height=0.0):
    if speed <= 0:
        raise ValueError("speed must be positive")
    theta = math.radians(angle_deg)
    vx, vy = speed * math.cos(theta), speed * math.sin(theta)
    flight = (vy + math.sqrt(vy ** 2 + 2 * G * height)) / G
    range_m = vx * flight
    max_height = height + vy ** 2 / (2 * G)
    points = []
    for i in range(21):
        t = flight * i / 20
        x = vx * t
        y = height + vy * t - 0.5 * G * t ** 2
        points.append((round(x, 2), round(max(y, 0.0), 2)))
    return ProjectileResult(speed, angle_deg, round(range_m, 2),
                            round(max_height, 2), round(flight, 2), points)


def with_drag(speed, angle_deg, drag=0.01, dt=0.01):
    """Euler integration with quadratic drag; returns landing distance."""
    theta = math.radians(angle_deg)
    x = y = 0.0
    vx, vy = speed * math.cos(theta), speed * math.sin(theta)
    time = 0.0
    while y >= 0 and time < 60:
        v = math.hypot(vx, vy)
        ax = -drag * v * vx
        ay = -G - drag * v * vy
        vx += ax * dt
        vy += ay * dt
        x += vx * dt
        y += vy * dt
        time += dt
    return round(x, 2), round(time, 2)


def best_angle(speed, height=0.0):
    """Scan angles for maximum range (45 degrees on flat ground)."""
    best = max(range(5, 86), key=lambda a: analyse(speed, a, height).range_m)
    return best, analyse(speed, best, height).range_m


def ascii_trajectory(result, rows=12, cols=60):
    grid = [[" "] * cols for _ in range(rows)]
    max_x = max(result.range_m, 1)
    max_y = max(result.max_height_m, 1)
    for x, y in result.trajectory:
        col = min(cols - 1, int(cols * x / max_x))
        row = rows - 1 - min(rows - 1, int(rows * y / max_y))
        grid[row][col] = "*"
    lines = ["".join(row) for row in grid]
    lines.append("-" * cols)
    return "\n".join(lines)


def compare_angles(speed, angles=(30, 45, 60)):
    lines = [f"Launch speed {speed} m/s"]
    for angle in angles:
        r = analyse(speed, angle)
        drag_range, _ = with_drag(speed, angle)
        lines.append(f"  {angle:2d} deg: range {r.range_m:6.2f} m, "
                     f"height {r.max_height_m:6.2f} m, "
                     f"time {r.flight_time_s:4.2f} s, "
                     f"with drag {drag_range} m")
    return "\n".join(lines)


if __name__ == "__main__":
    result = analyse(28, 45)
    print(compare_angles(28))
    print("Best angle:", best_angle(28))
    print(ascii_trajectory(result))
