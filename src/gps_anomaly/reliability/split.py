"""Pilot split by identical grid sequence, not by vehicle or trip ID."""
import hashlib
import numpy as np


def tokens(row):
    result = []
    for point in row:
        value = point if isinstance(point, (int, np.integer)) else point[0]
        if not isinstance(value, (int, np.integer)) or not 0 <= value < 6188:
            raise ValueError("invalid Porto grid token")
        result.append(int(value))
    if not 20 <= len(result) <= 50:
        raise ValueError("expected 20 to 50 Porto points")
    return result


def groups(data, seed):
    keys = [hashlib.sha256(np.asarray(tokens(row), dtype="<u2").tobytes()).hexdigest()
            for row in data]
    unique = sorted(set(keys))
    if len(unique) < 10:
        raise ValueError("need at least ten distinct grid sequences")
    np.random.default_rng(seed).shuffle(unique)
    a, b = len(unique) * 8 // 10, len(unique) * 9 // 10
    labels = {key: "fit" if i < a else "validation" if i < b else "calibration"
              for i, key in enumerate(unique)}
    indices = {name: [] for name in ("fit", "validation", "calibration")}
    for i, key in enumerate(keys):
        indices[labels[key]].append(i)
    return keys, indices
