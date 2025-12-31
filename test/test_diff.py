from __future__ import annotations

import json
from pathlib import Path

from dir_sentinel.core import diff_snapshots, scan_directory


def test_scan_and_diff(tmp_path: Path) -> None:
    root = tmp_path / "proj"
    root.mkdir()

    (root / "a.txt").write_text("hola", encoding="utf-8")
    (root / "b.txt").write_text("mundo", encoding="utf-8")

    snap1 = scan_directory(root)

    # cambios
    (root / "a.txt").write_text("hola!!!", encoding="utf-8")  # modified
    (root / "c.txt").write_text("nuevo", encoding="utf-8")    # added
    (root / "b.txt").unlink()                                  # removed

    snap2 = scan_directory(root)

    d = diff_snapshots(snap1, snap2)
    assert d.added == ["c.txt"]
    assert d.removed == ["b.txt"]
    assert d.modified == ["a.txt"]


def test_snapshot_is_json_serializable(tmp_path: Path) -> None:
    root = tmp_path / "x"
    root.mkdir()
    (root / "file.txt").write_text("ok", encoding="utf-8")

    snap = scan_directory(root, compute_hash=False)
    json.dumps(snap)  # no explota
