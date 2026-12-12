"""Back up, check and restore the task data file.

Used by the release and recovery runbook (docs/operations/release-and-recovery.md).

    python scripts/task_data.py backup  tasks.json            # -> backups/tasks-YYYYMMDD-HHMMSS.json
    python scripts/task_data.py check   backups/tasks-...json  # does it load? how many tasks?
    python scripts/task_data.py restore backups/tasks-...json tasks.json

A backup is only written, and a restore only replaces the file, if the source
loads with the application's own loader. Restore keeps the replaced file as
<name>.before-restore-<timestamp>.json, so a restore can itself be undone.
"""
import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Allow running as "python scripts/task_data.py" from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from storage.file_storage import FileStorageManager  # noqa: E402


class DataFileError(Exception):
    """The file is missing or cannot be loaded as task data."""


def _stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def check(path: Path) -> int:
    """Return the number of tasks in the file, or raise DataFileError."""
    if not path.is_file():
        raise DataFileError(f"{path} does not exist.")
    try:
        tasks = FileStorageManager().load(str(path))
    except Exception as e:  # any loader failure means the file is not usable
        raise DataFileError(f"{path} cannot be loaded: {type(e).__name__}: {e}") from e
    return len(tasks)


def backup(source: Path, backup_dir: Path) -> Path:
    """Copy a loadable data file into backup_dir. Returns the backup path."""
    check(source)
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f"{source.stem}-{_stamp()}{source.suffix}"
    shutil.copy2(source, target)
    return target


def restore(backup_file: Path, target: Path) -> Path | None:
    """Replace target with a loadable backup.

    Returns the path where the replaced file was kept, or None if target did not exist.
    """
    check(backup_file)
    kept = None
    if target.exists():
        kept = target.with_name(f"{target.stem}.before-restore-{_stamp()}{target.suffix}")
        shutil.copy2(target, kept)
    shutil.copy2(backup_file, target)
    return kept


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("backup", help="copy the data file into the backup folder")
    p.add_argument("file", type=Path)
    p.add_argument("--dir", type=Path, default=Path("backups"))

    p = sub.add_parser("check", help="check that a data file loads")
    p.add_argument("file", type=Path)

    p = sub.add_parser("restore", help="replace the data file with a backup")
    p.add_argument("backup", type=Path)
    p.add_argument("file", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.command == "backup":
            print(f"Backup written: {backup(args.file, args.dir)}")
        elif args.command == "check":
            print(f"OK: {args.file} loads, {check(args.file)} task(s).")
        elif args.command == "restore":
            kept = restore(args.backup, args.file)
            if kept:
                print(f"Previous file kept as: {kept}")
            print(f"Restored {args.file} from {args.backup}.")
    except DataFileError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
