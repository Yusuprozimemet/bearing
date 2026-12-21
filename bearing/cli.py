"""The command line: --version, ingest (stores a repository's history and PRs), changelog (prints it), snapshot (prints a repository's modules and imports at one commit), timeline (prints what each merge changed in the structure), page (writes one HTML file holding each merge's page data and its import graph) and direction (prints churn by area and week, the files that change together, and said vs done)."""

import argparse
import datetime
import json
import re
import sqlite3
import sys
from pathlib import Path

from bearing import __version__
from bearing.direction.config import ConfigError, load_config, load_rules
from bearing.direction.report import direction_report
from bearing.ingest.changelog import format_changelog, read_entries
from bearing.ingest.gh import GhError, fetch_prs
from bearing.ingest.history import GitError, read_first_parent
from bearing.ingest.mapping import (
    check_records,
    format_report,
    load_prs,
    map_history,
)
from bearing.page.data import page as page_steps
from bearing.page.html import render
from bearing.snapshot.cache import BlobCache
from bearing.snapshot.timeline import timeline
from bearing.snapshot.tree import SnapshotError, snapshot
from bearing.store.db import open_store, save


def _fail(message: str) -> int:
    print(f"bearing: {message}", file=sys.stderr)
    return 1


def _date(value: str) -> datetime.date:
    """A date in the store's YYYY-MM-DD form; anything else is an argument error."""
    message = f"not a date in YYYY-MM-DD form: '{value}'"
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise argparse.ArgumentTypeError(message)
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None


def _changelog(args) -> int:
    # Never creates the store: a missing file is an error, not an empty changelog.
    if Path(args.data).is_file():
        return _fail(f"cannot open store at {args.data}: not a directory")
    db = Path(args.data) / "bearing.db"
    if not db.is_file():
        return _fail(f"no store at {db}: run bearing ingest first")
    conn = sqlite3.connect(db)
    try:
        entries = read_entries(conn)
    except sqlite3.Error as exc:
        return _fail(f"cannot read store at {db}: {exc}")
    finally:
        conn.close()
    for line in format_changelog(entries, since=args.since, until=args.until):
        sys.stdout.write(f"{line}\n")
    return 0


def _snapshot(args) -> int:
    try:
        snap = snapshot(args.repo, args.ref)
    except SnapshotError as exc:
        return _fail(str(exc))
    sys.stdout.write(json.dumps(snap, sort_keys=True, indent=2) + "\n")
    return 0


def _timeline(args) -> int:
    # Never creates the store, as changelog: a missing file is an error.
    if Path(args.data).is_file():
        return _fail(f"cannot open store at {args.data}: not a directory")
    db = Path(args.data) / "bearing.db"
    if not db.is_file():
        return _fail(f"no store at {db}: run bearing ingest first")
    conn = None
    try:
        conn = open_store(args.data)  # applies 002_blobs.sql to a Day 5 store
        cache = BlobCache(conn)
        # All lines are computed before any is printed, so an error prints nothing on stdout.
        lines = timeline(args.repo, conn, cache)
        for line in lines:
            sys.stdout.write(f"{line}\n")
        conn.commit()
    except SnapshotError as exc:
        return _fail(str(exc))
    except sqlite3.Error as exc:
        return _fail(f"cannot read store at {db}: {exc}")
    finally:
        if conn is not None:
            conn.close()
    if args.stats:
        print(f"blobs parsed {cache.parsed}  cache hits {cache.hits}", file=sys.stderr)
    return 0


def _direction(args) -> int:
    # The config is read first, so a missing or broken one is an error whatever the store holds.
    # Its rules are read too, so a misspelt rule fails here and not after the report starts.
    try:
        areas, min_prs = load_config(args.config)
        rules = load_rules(args.config)
    except ConfigError as exc:
        return _fail(str(exc))
    # Never creates the store, as timeline: a missing file is an error.
    if Path(args.data).is_file():
        return _fail(f"cannot open store at {args.data}: not a directory")
    db = Path(args.data) / "bearing.db"
    if not db.is_file():
        return _fail(f"no store at {db}: run bearing ingest first")
    conn = None
    try:
        conn = sqlite3.connect(db)
        # All lines are computed before any is printed, so an error prints nothing on stdout.
        lines = direction_report(args.repo, conn, areas, min_prs, rules)
    except SnapshotError as exc:
        return _fail(str(exc))
    except sqlite3.Error as exc:
        return _fail(f"cannot read store at {db}: {exc}")
    finally:
        if conn is not None:
            conn.close()
    for line in lines:
        sys.stdout.write(f"{line}\n")
    return 0


def _page(args) -> int:
    # The config is read first, as direction does, so a missing or broken one is an error.
    try:
        areas, _ = load_config(args.config)
        rules = load_rules(args.config)
    except ConfigError as exc:
        return _fail(str(exc))
    # Never creates the store, as timeline: a missing file is an error.
    if Path(args.data).is_file():
        return _fail(f"cannot open store at {args.data}: not a directory")
    db = Path(args.data) / "bearing.db"
    if not db.is_file():  # before open_store, which would create one
        return _fail(f"no store at {db}: run bearing ingest first")
    conn = None
    try:
        conn = open_store(args.data)
        cache = BlobCache(conn)
        # Everything is computed before the file is opened, so an error leaves --out alone.
        data, graphs = page_steps(args.repo, conn, cache, areas, rules)
        conn.commit()
    except SnapshotError as exc:
        return _fail(str(exc))
    except sqlite3.Error as exc:
        return _fail(f"cannot read store at {db}: {exc}")
    finally:
        if conn is not None:
            conn.close()
    if Path(args.out).is_dir():
        return _fail(f"cannot write {args.out}: is a directory")
    try:
        Path(args.out).write_bytes(render(data, graphs).encode("utf-8"))
    except OSError as exc:
        return _fail(f"cannot write {args.out}: {exc.strerror or exc}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="bearing")
    parser.add_argument("--version", action="version", version=f"bearing {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    ingest = subparsers.add_parser(
        "ingest", help="store a repository's history and PRs"
    )
    ingest.add_argument("repo")
    ingest.add_argument("--prs", default=None)
    ingest.add_argument("--data", default=".bearing")
    ingest.add_argument("--branch", default="main")
    changelog = subparsers.add_parser(
        "changelog", help="print the changelog from a stored history"
    )
    changelog.add_argument("--since", type=_date, default=None)
    changelog.add_argument("--until", type=_date, default=None)
    changelog.add_argument("--data", default=".bearing")
    snap = subparsers.add_parser(
        "snapshot", help="print the modules and imports of a repository at one commit"
    )
    snap.add_argument("repo")
    snap.add_argument("ref")
    tl = subparsers.add_parser(
        "timeline", help="print what each merge changed in the structure"
    )
    tl.add_argument("repo")
    tl.add_argument("--data", default=".bearing")
    tl.add_argument("--stats", action="store_true")
    direction = subparsers.add_parser(
        "direction",
        help="print churn by area and week and the files that change together",
    )
    direction.add_argument("repo")
    direction.add_argument("--data", default=".bearing")
    direction.add_argument("--config", default="bearing.toml")
    page = subparsers.add_parser(
        "page", help="write one HTML file holding each merge's page data"
    )
    page.add_argument("repo")
    page.add_argument("--data", default=".bearing")
    page.add_argument("--config", default="bearing.toml")
    page.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if (
        args.command == "changelog"
        and args.since
        and args.until
        and args.since > args.until
    ):
        changelog.error(
            f"--since {args.since.isoformat()} is after --until {args.until.isoformat()}"
        )
    # Output and errors are UTF-8 whatever the console's code page; a stream without reconfigure
    # (a test's StringIO) is left as it is. Parsing comes first, so --version never touches a stream.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # An encoding alone would set the handler to "strict", and a lone surrogate in a path
    # would end in a traceback.
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    if args.command == "changelog":
        return _changelog(args)
    if args.command == "snapshot":
        return _snapshot(args)
    if args.command == "timeline":
        return _timeline(args)
    if args.command == "direction":
        return _direction(args)
    if args.command == "page":
        return _page(args)
    if args.command != "ingest":
        return 0

    # Read git and the PR records (file or gh) before the store is opened, so an error leaves
    # no store behind.
    try:
        commits = read_first_parent(args.repo, args.branch)
    except GitError as exc:
        return _fail(str(exc) or f"not a git repository: {args.repo}")
    except OSError as exc:
        return _fail(f"cannot run git in {args.repo}: {exc.strerror or exc}")
    if args.prs is None:
        try:
            records = fetch_prs(args.repo, args.branch)
        except GhError as exc:
            return _fail(str(exc))
    else:
        if Path(args.prs).is_dir():
            return _fail(f"cannot read {args.prs}: is a directory")
        try:
            records = load_prs(args.prs)
            check_records(args.prs, records)
        except json.JSONDecodeError as exc:
            return _fail(
                f"cannot read {args.prs}: not JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"
            )
        except UnicodeDecodeError:
            return _fail(f"cannot read {args.prs}: not UTF-8")
        except OSError as exc:
            return _fail(f"cannot read {args.prs}: {exc.strerror or exc}")
        except ValueError as exc:
            return _fail(str(exc))

    # gh stops at 1000 records (bearing/ingest/gh.py's --limit). 1001 cannot be one gh call's
    # output, so only exactly 1000 is said; it may still be a whole history.
    if len(records) == 1000:
        print(
            "bearing: warning: 1000 PR records is gh's limit; a history with more is cut",
            file=sys.stderr,
        )

    if Path(args.data).is_file():  # before open_store; the OS's reason differs by OS
        return _fail(f"cannot open store at {args.data}: not a directory")
    result = map_history(commits, records)
    try:
        conn = open_store(args.data)
        save(conn, commits, records, result)
        conn.close()
    except OSError as exc:
        return _fail(f"cannot open store at {args.data}: {exc.strerror or exc}")
    except sqlite3.Error as exc:
        return _fail(f"cannot open store at {args.data}: {exc}")
    for line in format_report(result):
        sys.stdout.write(f"{line}\n")
    return 0
