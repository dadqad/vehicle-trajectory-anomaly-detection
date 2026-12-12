import argparse
import csv
import json
import random
from pathlib import Path

from .core import fit, load_features, write_json, write_scores


def demo(output):
    root = Path(output)
    root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    for split, count in (("train", 100), ("test", 30)):
        with (root / f"{split}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["trajectory_id", "timestamp", "lat", "lon", "label"])
            for trip in range(count):
                anomaly = split == "test" and trip % 5 == 0
                speed = rng.uniform(0.0006, 0.001)
                for point in range(20):
                    lat = 31.2 + rng.uniform(-0.00003, 0.00003)
                    lon = 121.4 + point * speed
                    if anomaly and point == 10:
                        lat += 0.05
                    writer.writerow([f"{split}_{trip:04}", 1700000000 + trip * 1000 + point * 10, lat, lon, int(anomaly)])
    model = fit(load_features(root / "train.csv"))
    write_json(root / "model.json", model)
    write_scores(root / "scores.csv", load_features(root / "test.csv"), model)
    write_json(root / "run.json", {"seed": 42, "data": "synthetic smoke test only", "train_count": 100, "test_count": 30})
    print(f"Synthetic demo complete: {root.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Vehicle GPS trajectory anomaly baseline")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("demo")
    p.add_argument("--output", default="outputs/demo")
    p = commands.add_parser("fit")
    p.add_argument("--input", required=True)
    p.add_argument("--model", required=True)
    p = commands.add_parser("score")
    p.add_argument("--input", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        if args.command == "demo":
            demo(args.output)
        elif args.command == "fit":
            write_json(args.model, fit(load_features(args.input)))
        else:
            model = json.loads(Path(args.model).read_text(encoding="utf-8"))
            write_scores(args.output, load_features(args.input), model)
    except (ValueError, OSError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
