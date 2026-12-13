"""Exclusive stage directories for S009. All writes are under the local AB root."""
import hashlib
import json
import re
from contextlib import contextmanager
from pathlib import Path

SUITES = ("diagnostics", "comparison", "ablation")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def child(parent, name):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError(f"invalid identifier: {name!r}")
    path = parent / name
    if path.is_symlink() or path.resolve().parent != parent.resolve():
        raise ValueError(f"unsafe output path: {path}")
    return path


def run_path(root, name):
    if name.startswith("train_"):
        raise ValueError("train_ is reserved")
    return child(root, name)


def attempt_path(run, suite, case, attempt):
    if suite not in SUITES:
        raise ValueError("unknown suite")
    return child(child(child(run, suite), case), attempt)


def completed(folder):
    meta = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    if meta["status"] != "completed":
        raise ValueError("stage is not complete")
    for name, expected in meta["files"].items():
        path = folder / name
        if path.is_symlink() or path.resolve().parent != folder.resolve() or digest(path) != expected:
            raise ValueError(f"artifact mismatch: {name}")
    return meta


@contextmanager
def stage(folder, **metadata):
    folder.mkdir(parents=True, exist_ok=False)
    manifest = folder / "manifest.json"

    def save(state):
        temp = folder / ".manifest.tmp"
        temp.write_text(json.dumps(dict(metadata, status=state), indent=2), encoding="utf8")
        temp.replace(manifest)

    save("running")
    try:
        yield metadata
        metadata["files"] = {p.name: digest(p) for p in folder.iterdir()
                             if p.is_file() and p != manifest}
        save("completed")
    except BaseException as error:
        metadata["failure"] = type(error).__name__
        save("failed")
        raise
