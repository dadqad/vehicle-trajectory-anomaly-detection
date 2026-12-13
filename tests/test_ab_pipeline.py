import json
import tempfile
import unittest
from pathlib import Path

from gps_anomaly.reliability.masking import partition

try:
    import numpy as np
except ImportError:
    np = None


class MaskTests(unittest.TestCase):
    def test_partition(self):
        self.assertEqual(partition((0, 1, 2, 6, 7, 8, 9), strategy="cyclic"),
                         ((0, 6, 9), (1, 7), (2, 8)))
        for n in range(51):
            slots = tuple(i * 2 for i in range(n))
            for kind in ("cyclic", "block", "random"):
                parts = partition(slots, strategy=kind)
                self.assertEqual(parts, partition(slots, strategy=kind))
                self.assertEqual(sorted(x for part in parts for x in part), list(slots))
                sizes = list(map(len, parts))
                if n:
                    self.assertLessEqual(max(sizes) - min(sizes), 1)
        for bad in ((1, 1), (2, 1), (-1,)):
            with self.assertRaises(ValueError):
                partition(bad, strategy="random")


@unittest.skipIf(np is None, "Porto preparation requires numpy")
class PipelineTests(unittest.TestCase):
    def test_pilot(self):
        from experiments.porto_ab.run import prepare, views
        from experiments.porto_ab.paths import completed, digest
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "train_data_init.npy"
            arr = np.empty(321, dtype=object)
            for i in range(320):
                arr[i] = [[1000 + i + j, [0, 1]] for j in range(20 + i % 31)]
            arr[320] = arr[0]
            np.save(source, arr)
            run = root / "pilot"
            with self.assertRaises(ValueError):
                prepare(run, root / "test_data_init.npy", 1234)
            prepare(run, source, 1234)
            with np.load(run / "split/indices.npz") as idx:
                parts = [idx[k].tolist() for k in ("fit", "validation", "calibration")]
                self.assertEqual(sorted(sum(parts, [])), list(range(321)))
                self.assertTrue(any(0 in p and 320 in p for p in parts))
            self.assertEqual(views(run, 32, 2026), {"validation": 288, "calibration": 32})
            folder = run / "views"
            completed(folder)
            inputs = folder / "validation_inputs.jsonl"
            before = digest(inputs)
            with self.assertRaises(FileExistsError):
                views(run, 32, 2026)
            self.assertEqual(before, digest(inputs))
            gaps = {}
            for x, y in zip(inputs.read_text().splitlines(),
                            (folder / "validation_labels.jsonl").read_text().splitlines(), strict=True):
                row, label = json.loads(x), json.loads(y)
                self.assertEqual(set(row), {"sample_key", "source_key", "tokens"})
                self.assertEqual(row["sample_key"], label["sample_key"])
                slots = row["tokens"]
                hidden = tuple(i for i, x in enumerate(slots) if x is None)
                key = row["source_key"], label["condition"]
                self.assertEqual(len(hidden), 0 if key[1] == "none" else len(slots) * 3 // 10)
                self.assertEqual(gaps.setdefault(key, hidden), hidden)
            self.assertEqual(len(gaps), 96)
            other = root / "again"
            prepare(other, source, 1234)
            views(other, 32, 2026)
            self.assertEqual(before, digest(other / "views/validation_inputs.jsonl"))
            (run / "split/validation.npy").write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                views(run, 32, 2026)
