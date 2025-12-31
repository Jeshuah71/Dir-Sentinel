from __future__ import annotations

import fnmatch
import hashlib
import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .models import DiffResult, FileRecord


def _to_posix_relpath(root: Path, file_path: Path) -> str:
    return file_path.relative_to(root).as_posix()


def _is_excluded(rel_path_posix: str, exclude_patterns: Iterable[str]) -> bool:
    for pat in exclude_patterns:
        if fnmatch.fnmatch(rel_path_posix, pat):
            return True
    return False


def _sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_directory(
    root: Path,
    exclude: Iterable[str] = (),
    compute_hash: bool = True,
) -> dict:
    """
    Devuelve un snapshot serializable a JSON.
    """
    root = root.resolve()
    records: list[FileRecord] = []

    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = _to_posix_relpath(root, p)
        if _is_excluded(rel, exclude):
            continue

        st = p.stat()
        sha = _sha256_file(p) if compute_hash else None
        records.append(FileRecord(path=rel, size=st.st_size, mtime=st.st_mtime, sha256=sha))

    records.sort(key=lambda r: r.path)
    snapshot = {
        "meta": {
            "root": str(root),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "hashing": compute_hash,
        },
        "files": [asdict(r) for r in records],
    }
    return snapshot


def save_snapshot(snapshot: dict, output_file: Path) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")


def load_snapshot(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def diff_snapshots(old: dict, new: dict) -> DiffResult:
    old_map = {f["path"]: f for f in old.get("files", [])}
    new_map = {f["path"]: f for f in new.get("files", [])}

    old_paths = set(old_map)
    new_paths = set(new_map)

    added = sorted(new_paths - old_paths)
    removed = sorted(old_paths - new_paths)

    modified: list[str] = []
    common = old_paths & new_paths
    for p in sorted(common):
        a = old_map[p]
        b = new_map[p]

        # Si hay hash en ambos, es lo más confiable
        if a.get("sha256") and b.get("sha256"):
            if a["sha256"] != b["sha256"]:
                modified.append(p)
        else:
            # fallback: tamaño o mtime
            if a.get("size") != b.get("size") or float(a.get("mtime", 0)) != float(b.get("mtime", 0)):
                modified.append(p)

    return DiffResult(added=added, removed=removed, modified=modified)
