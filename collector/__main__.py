"""Command line: python -m collector run <project> | refresh <project> | finish <project> | index"""
from __future__ import annotations

import argparse
import os

from .common import ROOT
from .pipeline import build_index, finish, refresh, run


def load_env() -> None:
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            if sep and not key.strip().startswith("#") and value.strip():
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def main() -> None:
    parser = argparse.ArgumentParser(prog="collector")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("run", help="collect a project's sources and analyse them")
    p.add_argument("project")
    p.add_argument("--no-analysis", action="store_true", help="collect and count only")
    p = commands.add_parser("refresh", help="add newly saved video notes to the corpus on this computer")
    p.add_argument("project")
    p = commands.add_parser("finish", help="link citations and recount after writing reports by hand")
    p.add_argument("project")
    commands.add_parser("index", help="rebuild projects/index.json")
    args = parser.parse_args()
    load_env()
    if args.command == "index":
        return build_index()
    if args.command == "run":
        result = run(args.project, not args.no_analysis)
    else:
        result = {"refresh": refresh, "finish": finish}[args.command](args.project)
    print(f"\n{result.get('items', 0)} items, {len(result.get('reports', []))} reports")
    for problem in result["problems"]:
        print(f"  ! {problem}")
    if not result["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
