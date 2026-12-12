#!/usr/bin/env python3
"""Safely preview and clean up old Gemini Antigravity brain and conversation data.

Dry-run by default. Pass --execute to permanently delete matching items.
"""

import argparse
import os
import pathlib
import re
import shutil
import sys
import time
from typing import Dict, List, Set, Tuple

UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
DELETABLE_CONV_EXTS = {".db", ".pb"}
PROTECTED_SIDECAR_SUFFIXES = (".db-wal", ".db-shm")


def is_uuid(value: str) -> bool:
    return bool(UUID_RE.match(value))


def extract_conv_uuid(filename: str) -> Tuple[str, str]:
    """Return (uuid, ext) for UUID-named conversation files, or ('', '') if not a match."""
    for suffix in PROTECTED_SIDECAR_SUFFIXES:
        if filename.endswith(suffix):
            stem = filename[: -len(suffix)]
            return (stem, suffix) if is_uuid(stem) else ("", "")
    p = pathlib.Path(filename)
    if p.suffix in DELETABLE_CONV_EXTS and is_uuid(p.stem):
        return (p.stem, p.suffix)
    return ("", "")


def inspect_brain_dir(
    dir_path: pathlib.Path, brain_root_resolved: pathlib.Path
) -> Tuple[float, int, int, List[str]]:
    """Return (latest_mtime, total_bytes, file_count, external_symlinks)."""
    latest_mtime = dir_path.lstat().st_mtime
    total_bytes = 0
    file_count = 0
    external_symlinks: List[str] = []

    for root, dirs, files in os.walk(dir_path, followlinks=False):
        root_path = pathlib.Path(root)
        try:
            st_root = os.lstat(root)
            if st_root.st_mtime > latest_mtime:
                latest_mtime = st_root.st_mtime
        except OSError:
            pass

        for name in dirs + files:
            entry_path = root_path / name
            try:
                st = os.lstat(entry_path)
            except OSError:
                continue

            if st.st_mtime > latest_mtime:
                latest_mtime = st.st_mtime

            if os.path.islink(entry_path):
                try:
                    raw_target = os.readlink(entry_path)
                    resolved = (
                        pathlib.Path(raw_target).resolve()
                        if os.path.isabs(raw_target)
                        else (root_path / raw_target).resolve()
                    )
                    try:
                        resolved.relative_to(brain_root_resolved)
                    except ValueError:
                        external_symlinks.append(f"{entry_path} -> {raw_target}")
                except OSError:
                    external_symlinks.append(f"{entry_path} -> <unreadable>")
            elif name in files:
                total_bytes += st.st_size
                file_count += 1

    return latest_mtime, total_bytes, file_count, external_symlinks


def fmt_mb(num_bytes: int) -> str:
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def fmt_ts(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))


def positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid integer: {value}") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("--days must be >= 1")
    return parsed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Preview (dry-run) or delete old Gemini Antigravity brain/ directories "
            "and conversations/ history files."
        )
    )
    parser.add_argument(
        "--days",
        type=positive_int,
        default=10,
        help="Target items whose latest modification time is older than N days (default: 10).",
    )
    parser.add_argument(
        "--scope",
        choices=("brain", "conversations", "both"),
        default="both",
        help="Cleanup scope: brain, conversations, or both (default: both).",
    )
    parser.add_argument(
        "--exclude-id",
        action="append",
        default=[],
        metavar="UUID",
        help="Conversation UUID to protect from deletion (repeatable).",
    )
    parser.add_argument(
        "--base-dir",
        type=pathlib.Path,
        default=pathlib.Path.home() / ".gemini" / "antigravity",
        help="Antigravity data root directory (default: ~/.gemini/antigravity).",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually delete matching items. Without this flag, runs in dry-run mode.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print every targeted conversation file as well as brain directories.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    base_dir = args.base_dir.expanduser()
    brain_dir = base_dir / "brain"
    conv_dir = base_dir / "conversations"

    if not base_dir.exists():
        print(f"Error: base directory does not exist: {base_dir}", file=sys.stderr)
        return 1

    now = time.time()
    cutoff = now - args.days * 86400
    excluded_ids: Set[str] = {cid.strip().lower() for cid in args.exclude_id if cid.strip()}

    # 1. Scan brain/ (always scanned if present so cross-directory recency guard works)
    brain_info: Dict[str, Tuple[pathlib.Path, float, int, int, List[str]]] = {}
    recent_brain_ids: Set[str] = set()
    if brain_dir.is_dir():
        brain_root_resolved = brain_dir.resolve()
        for entry in sorted(brain_dir.iterdir()):
            if not entry.is_dir() or entry.is_symlink() or not is_uuid(entry.name):
                continue
            cid = entry.name.lower()
            latest, size, fcount, ext_links = inspect_brain_dir(entry, brain_root_resolved)
            brain_info[cid] = (entry, latest, size, fcount, ext_links)
            if latest >= cutoff or cid in excluded_ids:
                recent_brain_ids.add(cid)

    # 2. Scan conversations/ (always scanned if present for cross-directory recency & WAL/SHM guard)
    conv_deletable_files: List[Tuple[str, pathlib.Path, float, int]] = []
    recent_conv_ids: Set[str] = set()
    active_sidecar_ids: Set[str] = set()
    if conv_dir.is_dir():
        for entry in sorted(conv_dir.iterdir()):
            if not entry.is_file() or entry.is_symlink():
                continue
            cid, ext = extract_conv_uuid(entry.name)
            if not cid:
                continue
            cid_lower = cid.lower()
            try:
                st = entry.lstat()
            except OSError:
                continue
            if ext in PROTECTED_SIDECAR_SUFFIXES:
                # Any WAL/SHM sidecar protects its parent DB from deletion
                active_sidecar_ids.add(cid_lower)
                recent_conv_ids.add(cid_lower)
                continue
            if st.st_mtime >= cutoff or cid_lower in excluded_ids:
                recent_conv_ids.add(cid_lower)
            else:
                conv_deletable_files.append((cid_lower, entry, st.st_mtime, st.st_size))

    protected_ids = excluded_ids | recent_brain_ids | recent_conv_ids | active_sidecar_ids

    # 3. Determine candidates and skipped warnings
    brain_candidates: List[Tuple[str, pathlib.Path, float, int, int]] = []
    brain_skipped_reasons: List[str] = []
    brain_kept_count = 0
    brain_kept_bytes = 0

    for cid, (entry, latest, size, fcount, ext_links) in brain_info.items():
        if latest >= cutoff:
            brain_kept_count += 1
            brain_kept_bytes += size
        elif cid in excluded_ids:
            brain_kept_count += 1
            brain_kept_bytes += size
            brain_skipped_reasons.append(f"brain/{entry.name}: excluded via --exclude-id")
        elif cid in recent_conv_ids or cid in active_sidecar_ids:
            brain_kept_count += 1
            brain_kept_bytes += size
            brain_skipped_reasons.append(
                f"brain/{entry.name}: skipped (recent or active conversation file)"
            )
        elif ext_links:
            brain_kept_count += 1
            brain_kept_bytes += size
            brain_skipped_reasons.append(
                f"brain/{entry.name}: skipped (external symlink detected: {ext_links[0]})"
            )
        else:
            brain_candidates.append((cid, entry, latest, size, fcount))

    conv_candidates: List[Tuple[str, pathlib.Path, float, int]] = []
    conv_skipped_reasons: List[str] = []
    for cid, entry, mtime, size in conv_deletable_files:
        if cid in protected_ids:
            reason = (
                "excluded via --exclude-id"
                if cid in excluded_ids
                else "active WAL/SHM sidecar"
                if cid in active_sidecar_ids
                else "recent brain directory or sibling conversation file"
            )
            conv_skipped_reasons.append(f"conversations/{entry.name}: skipped ({reason})")
        else:
            conv_candidates.append((cid, entry, mtime, size))

    # Count kept conversation files
    conv_kept_count = 0
    conv_kept_bytes = 0
    if conv_dir.is_dir():
        cand_paths = {item[1] for item in conv_candidates}
        for entry in conv_dir.iterdir():
            if not entry.is_file() or entry.is_symlink():
                continue
            cid, _ = extract_conv_uuid(entry.name)
            if not cid:
                continue
            if entry not in cand_paths:
                try:
                    conv_kept_count += 1
                    conv_kept_bytes += entry.lstat().st_size
                except OSError:
                    pass

    mode_label = "EXECUTE" if args.execute else "DRY RUN"
    print(f"=== Gemini Antigravity Cleanup [{mode_label}] ===")
    print(f"Base dir : {base_dir}")
    print(f"Scope    : {args.scope}")
    print(f"Cutoff   : > {args.days} days (before {fmt_ts(cutoff)})")
    if excluded_ids:
        print(f"Excluded : {', '.join(sorted(excluded_ids))}")
    print()

    do_brain = args.scope in ("brain", "both")
    do_conv = args.scope in ("conversations", "both")

    reclaimed_bytes = 0
    deleted_brain = 0
    deleted_conv = 0
    errors: List[str] = []

    if do_brain:
        cand_bytes = sum(item[3] for item in brain_candidates)
        print(
            f"[brain/] Targets: {len(brain_candidates)} dirs ({fmt_mb(cand_bytes)}) | "
            f"Kept: {brain_kept_count} dirs ({fmt_mb(brain_kept_bytes)})"
        )
        for _, entry, latest, size, fcount in sorted(brain_candidates, key=lambda x: x[2]):
            age_days = (now - latest) / 86400
            action = "DELETE" if args.execute else "WOULD DELETE"
            print(
                f"  {action}: {entry.name} | age={age_days:.1f}d | "
                f"last_mod={fmt_ts(latest)} | files={fcount} | {fmt_mb(size)}"
            )
            if args.execute:
                try:
                    shutil.rmtree(entry)
                    deleted_brain += 1
                    reclaimed_bytes += size
                except OSError as exc:
                    errors.append(f"Failed to delete {entry}: {exc}")
        if brain_skipped_reasons:
            print("  Safety skips:")
            for reason in brain_skipped_reasons:
                print(f"    - {reason}")
        print()

    if do_conv:
        cand_bytes = sum(item[3] for item in conv_candidates)
        print(
            f"[conversations/] Targets: {len(conv_candidates)} files ({fmt_mb(cand_bytes)}) | "
            f"Kept: {conv_kept_count} files ({fmt_mb(conv_kept_bytes)})"
        )
        sorted_convs = sorted(conv_candidates, key=lambda x: x[2])
        for idx, (_, entry, mtime, size) in enumerate(sorted_convs):
            age_days = (now - mtime) / 86400
            if args.verbose or idx < 10:
                action = "DELETE" if args.execute else "WOULD DELETE"
                print(
                    f"  {action}: {entry.name} | age={age_days:.1f}d | "
                    f"last_mod={fmt_ts(mtime)} | {fmt_mb(size)}"
                )
            if args.execute:
                try:
                    entry.unlink()
                    deleted_conv += 1
                    reclaimed_bytes += size
                except OSError as exc:
                    errors.append(f"Failed to delete {entry}: {exc}")
        if not args.verbose and len(sorted_convs) > 10:
            print(f"  ... and {len(sorted_convs) - 10} more files (pass --verbose to list all)")
        if conv_skipped_reasons:
            print("  Safety skips:")
            for reason in conv_skipped_reasons:
                print(f"    - {reason}")
        print()

    total_target_bytes = (
        (sum(item[3] for item in brain_candidates) if do_brain else 0)
        + (sum(item[3] for item in conv_candidates) if do_conv else 0)
    )

    if args.execute:
        print(
            f"Summary: Deleted {deleted_brain} brain dir(s) and {deleted_conv} conversation file(s); "
            f"reclaimed {fmt_mb(reclaimed_bytes)}."
        )
    else:
        print(
            f"Summary (DRY RUN): Would reclaim {fmt_mb(total_target_bytes)} total. "
            "No files were modified. Re-run with --execute to delete."
        )

    if errors:
        print("\nErrors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
