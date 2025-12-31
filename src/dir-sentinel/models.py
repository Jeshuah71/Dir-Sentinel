from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class FileRecord:
    path: str           # ruta relativa (con /)
    size: int
    mtime: float        # timestamp
    sha256: Optional[str] = None


@dataclass(frozen=True)
class DiffResult:
    added: list[str]
    removed: list[str]
    modified: list[str]
