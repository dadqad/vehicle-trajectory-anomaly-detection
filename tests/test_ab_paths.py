import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from experiments.porto_ab.paths import attempt_path, completed, run_path, stage


class PathTests(unittest.TestCase):
    def test_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = run_path(Path(tmp), "pilot")
            for suite in ("comparison", "ablation"):
                path = attempt_path(run, suite, "base", "r01")
                with stage(path):
                    (path / "scores").write_text(suite)
                    with self.assertRaises(ValueError):
                        completed(path)
            with stage(attempt_path(run, "ablation", "base", "r02")):
                pass
            for suite in ("comparison", "ablation"):
                path = attempt_path(run, suite, "base", "r01")
                completed(path)
                self.assertEqual((path / "scores").read_text(), suite)
            (path / "scores").write_text("changed")
            with self.assertRaises(ValueError):
                completed(path)

    def test_race(self):
        with tempfile.TemporaryDirectory() as tmp:
            def create(_):
                try:
                    with stage(Path(tmp) / "unique"):
                        return True
                except FileExistsError:
                    return False
            with ThreadPoolExecutor(2) as pool:
                self.assertEqual(sum(pool.map(create, range(2))), 1)

    def test_invalid_and_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("", "..", "/tmp", "train_a", "a/b", "a\\b"):
                with self.assertRaises(ValueError):
                    run_path(Path(tmp), name)
            path = Path(tmp) / "fail"
            with self.assertRaises(RuntimeError), stage(path):
                raise RuntimeError
            with self.assertRaises(ValueError):
                completed(path)
