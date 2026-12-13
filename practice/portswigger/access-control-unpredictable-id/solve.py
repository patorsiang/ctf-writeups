#!/usr/bin/env python3
"""Terminal solver skeleton — works on a bare box (no jupyter needed).

Run:  python3 solve.py      (use ~/.venvs/ctf/bin/python for z3/pwntools/pyjwt)
Keep every step here so this file *is* the reproducible solve for the write-up.
"""
import sys

# webkit is stdlib-only; point at it and the session survives the whole run.
sys.path.insert(0, "/Users/napatcholthaipanich/Dev/ctf-writeups/tools/webkit")
from web_probe import build_opener, do           # noqa: E402
from payloads import PAYLOADS                     # noqa: E402

LAB = "https://CHANGE-ME"
op = build_opener()                               # keeps cookies across every do() below


def show(code, hdrs, body, n=600):
    print(code, len(body), "bytes", hdrs.get("Content-Type", ""))
    print(body.decode("utf-8", "replace")[:n])


def main():
    # --- solve here ---
    show(*do(op, "GET", LAB))


if __name__ == "__main__":
    main()
