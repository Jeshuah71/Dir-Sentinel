from __future__ import annotations

import argparse
from pathlib import Path

from .core import diff_snapshots, load_snapshot, save_snapshot, scan_directory


def cmd_scan(args: argparse.Namespace) -> int:
    root = Path(args.path)
    snapshot = scan_directory(
        root=root,
        exclude=args.exclude or [],
        compute_hash=not args.no_hash,
    )
    save_snapshot(snapshot, Path(args.output))
    print(f"✅ Snapshot guardado en: {args.output}")
    print(f"   Archivos: {len(snapshot['files'])} | Hashing: {snapshot['meta']['hashing']}")
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    old = load_snapshot(Path(args.old))
    new = load_snapshot(Path(args.new))
    result = diff_snapshots(old, new)

    print("=== dir-sentinel diff ===")
    print(f"Added:    {len(result.added)}")
    print(f"Removed:  {len(result.removed)}")
    print(f"Modified: {len(result.modified)}")

    if result.added:
        print("\n[Added]")
        for p in result.added:
            print(f" + {p}")
    if result.removed:
        print("\n[Removed]")
        for p in result.removed:
            print(f" - {p}")
    if result.modified:
        print("\n[Modified]")
        for p in result.modified:
            print(f" * {p}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sentinel", description="Snapshot y diff de directorios")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Crear snapshot de un directorio")
    p_scan.add_argument("path", help="Ruta del directorio a escanear")
    p_scan.add_argument("-o", "--output", required=True, help="Archivo JSON de salida")
    p_scan.add_argument("--exclude", action="append", default=[], help="Patrón a excluir (se puede repetir)")
    p_scan.add_argument("--no-hash", action="store_true", help="No calcular SHA256 (más rápido)")
    p_scan.set_defaults(func=cmd_scan)

    p_diff = sub.add_parser("diff", help="Comparar dos snapshots")
    p_diff.add_argument("old", help="Snapshot viejo (JSON)")
    p_diff.add_argument("new", help="Snapshot nuevo (JSON)")
    p_diff.set_defaults(func=cmd_diff)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
