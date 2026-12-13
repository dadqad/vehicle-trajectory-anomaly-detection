"""Pair injection variants before introducing identical explicit observation gaps."""
import hashlib
import numpy as np

CONDITIONS = ("none", "random", "block")


def stable_seed(key):
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


def missing(n, condition, key, seed):
    rng = np.random.default_rng(stable_seed(f"{key}|{condition}|0.3|{seed}"))
    k = n * 3 // 10
    if condition == "none":
        return set()
    if condition == "block":
        start = int(rng.integers(n - k + 1))
        return set(range(start, start + k))
    if condition == "random":
        return set(rng.choice(n, k, replace=False).tolist())
    raise ValueError(condition)


def pairs(key, original, generate, seed, conditions=CONDITIONS, inject=True):
    variants = [("original", original, [])]
    if inject:
        for name, prob in (("detour", 0.1), ("switch", 0.3)):
            rng = np.random.RandomState(stable_seed(f"{key}|{name}|1234") % 2**32)
            rows, labels = generate([original], [0], anomaly_type=name, level=3,
                                    point_prob=prob, observed_ratio=1.0, rng=rng,
                                    map_size=(52, 119), interval=15, no_time_perturb=True)
            variants.append((name, rows[0], [i for i, x in enumerate(labels[0]) if x]))
    for condition in conditions:
        hide = missing(len(original), condition, key, seed)
        for name, row, intended in variants:
            sample = hashlib.sha256(f"{key}|{condition}|{name}".encode()).hexdigest()
            changed = [i for i, (a, b) in enumerate(zip(original, row, strict=True)) if a != b]
            visible = [None if i in hide else int(x) for i, x in enumerate(row)]
            yield (dict(sample_key=sample, source_key=key, tokens=visible),
                   dict(sample_key=sample, source_key=key, variant=name, condition=condition,
                        intended=intended, changed=changed, visible_changes=len(set(changed)-hide)))
