"""CPU preparation of trusted Porto training arrays. No torch import or training."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from experiments.porto_ab.paths import child, completed, digest, run_path, stage
from gps_anomaly.reliability.split import groups, tokens
from gps_anomaly.reliability.views import CONDITIONS, pairs
from third_party.D2TAD.preprocessing.generate_anomaly_datasets import generate_mstoatd_outliers


def prepare(run, source, seed):
    if source.resolve().name != "train_data_init.npy":
        raise ValueError("only trusted train_data_init.npy is accepted")
    checksum = digest(source)
    data = np.load(source, allow_pickle=True)
    keys, indices = groups(data, seed)
    with stage(run, input_sha256=checksum, seed=seed, grouping="grid_sequence_pilot",
               numpy=np.__version__) as meta:
        with stage(run / "split", input_sha256=checksum):
            for name, ids in indices.items():
                np.save(run / "split" / (name + ".npy"), data[ids])
            np.savez(run / "split" / "indices.npz", keys=np.asarray(keys), **indices)
        meta["split_sha256"] = digest(run / "split" / "manifest.json")
        meta["rows"] = {name: len(ids) for name, ids in indices.items()}
    return meta["rows"]


def views(run, sources, seed):
    split = child(run, "split")
    meta = completed(run)
    if digest(split / "manifest.json") != meta["split_sha256"]:
        raise ValueError("split manifest changed")
    completed(split)
    counts = {}
    with np.load(split / "indices.npz") as saved:
        keys = saved["keys"]
        selection = {}
        for name in ("validation", "calibration"):
            unique = {}
            for j, idx in enumerate(saved[name]):
                unique.setdefault(str(keys[idx]), j)
            items = sorted(unique.items())
            np.random.default_rng(1234 if name == "validation" else 4321).shuffle(items)
            if name == "validation":
                if not 1 <= sources <= len(items):
                    raise ValueError(f"available validation groups: {len(items)}")
                items = items[:sources]
            selection[name] = items

    folder = run / "views"
    with stage(folder, observation_seed=seed, injection_seed=1234, sources=sources,
               split_sha256=meta["split_sha256"]) as info:
        for name, items in selection.items():
            data = np.load(split / (name + ".npy"), allow_pickle=True)
            records = []
            for i, (key, idx) in enumerate(items):
                inject = name == "validation"
                conditions = CONDITIONS if inject else (CONDITIONS[i % len(CONDITIONS)],)
                records.extend(pairs(key, tokens(data[idx]), generate_mstoatd_outliers,
                                     seed, conditions, inject))
            np.random.default_rng(seed).shuffle(records)
            counts[name] = len(records)
            for col, suffix in enumerate(("inputs", "labels")):
                with (folder / f"{name}_{suffix}.jsonl").open("x", encoding="utf8") as out:
                    for record in records:
                        out.write(json.dumps(record[col]) + "\n")
        info["rows"] = counts
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "views"):
        p = commands.add_parser(name)
        p.add_argument("--run", type=Path, required=True)
        if name == "prepare":
            p.add_argument("--input", type=Path, required=True, help="trusted local NumPy object array")
            p.add_argument("--seed", type=int, default=1234)
        else:
            p.add_argument("--split", choices=["validation"], default="validation")
            p.add_argument("--sources", type=int, default=32)
            p.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    root = child(child(ROOT, "outputs"), "porto_ab")
    run = run_path(root, args.run.name)
    if args.run.absolute() != run:
        parser.error("--run must be outputs/porto_ab/<run_id> under the repository root")
    if args.command == "prepare":
        print(prepare(run, args.input, args.seed))
    else:
        print(views(run, args.sources, args.seed))


if __name__ == "__main__":
    main()
