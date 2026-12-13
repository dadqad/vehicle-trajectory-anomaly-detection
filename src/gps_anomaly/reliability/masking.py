"""Balanced reference strategies for S007."""
import random


def partition(positions: tuple[int, ...], *, strategy: str, groups: int = 3,
              seed: int = 1234) -> tuple[tuple[int, ...], ...]:
    if strategy not in ("random", "cyclic", "block") or groups < 1:
        raise ValueError("invalid strategy or group count")
    if any(i < 0 for i in positions) or any(a >= b for a, b in zip(positions, positions[1:])):
        raise ValueError("expected strictly increasing nonnegative slots")
    if not positions:
        return ()
    g = min(groups, len(positions))
    if strategy == "cyclic":
        return tuple(positions[i::g] for i in range(g))
    order = list(positions)
    if strategy == "random":
        random.Random(seed).shuffle(order)
    size, extra = divmod(len(order), g)
    start = 0
    result = []
    for i in range(g):
        end = start + size + (i < extra)
        result.append(tuple(sorted(order[start:end])))
        start = end
    return tuple(result)
