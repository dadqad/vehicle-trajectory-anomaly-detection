import csv
import json
import math
from pathlib import Path
from statistics import median

FEATURES = ("distance_m", "duration_s", "mean_speed_mps", "max_speed_mps", "displacement_ratio")


def distance(a, b):
    lat1, lat2 = math.radians(a[1]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = math.radians(b[2] - a[2])
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(min(1.0, max(0.0, h))))


def load_features(path):
    groups = {}
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"trajectory_id", "timestamp", "lat", "lon"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Missing required fields: {sorted(required)}")
        for line, row in enumerate(reader, 2):
            key = (row["trajectory_id"] or "").strip()
            try:
                t, lat, lon = (float(row[k]) for k in ("timestamp", "lat", "lon"))
            except (ValueError, TypeError) as error:
                raise ValueError(f"Line {line}: invalid numeric value") from error
            if not key or not all(math.isfinite(v) for v in (t, lat, lon)) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError(f"Line {line}: invalid ID, time or coordinates")
            groups.setdefault(key, []).append((t, lat, lon))
    if not groups:
        raise ValueError("No trajectories found")
    result = {}
    for key, points in sorted(groups.items()):
        points.sort()
        if len(points) < 2:
            raise ValueError(f"Trajectory {key}: at least two points required")
        gaps = [b[0] - a[0] for a, b in zip(points, points[1:])]
        if min(gaps) <= 0:
            raise ValueError(f"Trajectory {key}: duplicate timestamp")
        distances = [distance(a, b) for a, b in zip(points, points[1:])]
        length = sum(distances)
        duration = points[-1][0] - points[0][0]
        values = [length, duration, length / duration, max(d / t for d, t in zip(distances, gaps)), distance(points[0], points[-1]) / length if length else 0.0]
        if not all(math.isfinite(v) for v in values):
            raise ValueError(f"Trajectory {key}: non-finite derived feature")
        result[key] = values
    return result


def score(values, model):
    return max(abs(x - c) / s for x, c, s in zip(values, model["center"], model["scale"]))


def fit(rows):
    columns = list(zip(*rows.values()))
    center = [median(col) for col in columns]
    scale = [max(1.4826 * median(abs(x - c) for x in col), abs(c) * 0.01, 1e-6) for col, c in zip(columns, center)]
    model = {"version": 1, "features": list(FEATURES), "center": center, "scale": scale, "threshold_quantile": 0.99, "training_trajectories": len(rows)}
    scores = sorted(score(v, model) for v in rows.values())
    model["threshold"] = scores[max(0, math.ceil(0.99 * len(scores)) - 1)]
    return model


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def write_scores(path, rows, model):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["trajectory_id", "anomaly_score", "is_anomaly", *FEATURES])
        for key, values in rows.items():
            value = score(values, model)
            writer.writerow([key, value, int(value > model["threshold"]), *values])
