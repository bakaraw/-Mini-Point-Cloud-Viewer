from math import isfinite


def parse_points(content):
    points = []
    skipped_lines = 0

    for line in content.splitlines():
        parts = line.split(b",")
        if len(parts) != 3:
            skipped_lines += 1
            continue

        try:
            x = float(parts[0])
            y = float(parts[1])
            z = float(parts[2])
        except ValueError:
            skipped_lines += 1
            continue

        if not (isfinite(x) and isfinite(y) and isfinite(z)):
            skipped_lines += 1
            continue

        points.append((x, y, z))

    return points, skipped_lines
