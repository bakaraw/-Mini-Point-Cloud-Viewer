from math import isfinite
from statistics import mean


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


def summarize_points(points, skipped_lines):
    stats = {
        "valid_points": len(points),
        "skipped_lines": skipped_lines,
        "bounding_box": None,
        "centroid": None,
    }
    if not points:
        return stats

    coordinates = {"x": [], "y": [], "z": []}
    for x, y, z in points:
        coordinates["x"].append(x)
        coordinates["y"].append(y)
        coordinates["z"].append(z)

    bounding_box = {}
    centroid = {}
    for axis, values in coordinates.items():
        bounding_box[axis] = {"min": min(values), "max": max(values)}
        centroid[axis] = mean(values)

    stats["bounding_box"] = bounding_box
    stats["centroid"] = centroid
    return stats

def sample_points(points, limit):
    if len(points) <= limit:
        return points

    sampled = []
    # Spread the sample from the first point to the last point in file order.
    last_index = len(points) - 1
    for index in range(limit):
        point_index = index * last_index // (limit - 1)
        sampled.append(points[point_index])
    return sampled
