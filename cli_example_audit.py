"""Find retired launcher names in Python string literals without importing the code."""
import argparse
import ast
from pathlib import Path
import re
import sys
import tokenize


def find(source, old):
    parts = old.split()
    if not parts:
        raise ValueError("empty launcher")
    # Do not confuse a qualified path, filename suffix, or partial word with the launcher.
    edge = r"[\w./\\:@-]"
    pattern = re.compile(r"(?<!" + edge + ")" + r"[ \t]+".join(map(re.escape, parts)) + r"(?!" + edge + ")")
    tree = ast.parse(source)
    # Constant segments of f-strings have useful text but not precise columns.
    return sorted({n.lineno for n in ast.walk(tree)
                   if isinstance(n, ast.Constant) and isinstance(n.value, str)
                   and pattern.search(n.value)})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--old", required=True, help="retired launcher, e.g. 'python cli.py'")
    ap.add_argument("--new", required=True, help="installed launcher to suggest")
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args()
    status = 0
    for path in args.files:
        try:
            with tokenize.open(path) as f:
                found = find(f.read(), args.old)
        except (SyntaxError, ValueError, OSError) as exc:
            print(f"{path}: could not audit: {exc}", file=sys.stderr)
            status = 2
            continue
        for line in found:
            print(f"{path}:{line}: retired launcher {args.old!r}; suggest {args.new!r}")
        if found and status == 0:
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
