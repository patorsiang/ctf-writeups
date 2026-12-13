#!/usr/bin/env python3
"""Readability gate for write-ups. Stdlib only, no pip install.

  python3 readability.py WRITEUP.md            # report + PASS/FAIL against the band
  python3 readability.py WRITEUP.md --min 8 --max 14
  python3 readability.py --selftest

Measures PROSE only: fenced code, inline code, HTML comments, link URLs and
markdown markup are stripped first, so code blocks don't skew the score.
Flesch-Kincaid grade band default 6-10: balanced for teaching, centered on the
house style (~7-8). Ceiling keeps it readable by a 15-20yo; floor flags over-simplifying.
"""
import argparse
import re
import sys

_VOWELS = "aeiouy"


def strip_markdown(text):
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)        # HTML comments
    text = re.sub(r"```.*?```", " ", text, flags=re.S)          # fenced code
    text = re.sub(r"`[^`]*`", " ", text)                        # inline code
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)      # links/images -> text
    text = re.sub(r"https?://\S+", " ", text)                   # bare URLs
    text = re.sub(r"[#>*_|`~-]", " ", text)                     # md markers
    return text


def syllables(word):
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    n = len(groups)
    if word.endswith("e") and not word.endswith(("le", "ie")):
        n -= 1                                                  # silent e
    return max(1, n)


def measure(text):
    prose = strip_markdown(text)
    sentences = [s for s in re.split(r"[.!?]+", prose) if s.strip()]
    words = re.findall(r"[A-Za-z']+", prose)
    if not sentences or not words:
        return None
    ns, nw = len(sentences), len(words)
    syl = sum(syllables(w) for w in words)
    wps, spw = nw / ns, syl / nw
    grade = 0.39 * wps + 11.8 * spw - 15.59
    ease = 206.835 - 1.015 * wps - 84.6 * spw
    return {"words": nw, "sentences": ns, "wps": wps,
            "grade": grade, "ease": ease, "age": grade + 5}


def _selftest():
    easy = measure("The cat sat on the mat. The dog ran to the man. We all had fun.")
    hard = measure("The epistemological ramifications of phenomenological hermeneutics "
                   "necessitate a reconceptualization of intersubjective paradigms.")
    assert easy["grade"] < hard["grade"], (easy["grade"], hard["grade"])
    assert easy["grade"] < 6, easy["grade"]
    assert syllables("cat") == 1 and syllables("table") == 2 and syllables("area") >= 2
    # code blocks must not count
    m = measure("Run it.\n\n```\nxyzzy plugh frobnicate quux\n```\n\nIt works.")
    assert m["words"] == 4, m["words"]
    print("readability selftest OK")


def main():
    ap = argparse.ArgumentParser(description="write-up readability gate")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--min", type=float, default=6.0, help="min FK grade (flags over-simplifying)")
    ap.add_argument("--max", type=float, default=10.0, help="max FK grade (keeps it teaching-grade)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        _selftest(); return
    if not args.file:
        ap.error("give a file or --selftest")
    m = measure(open(args.file, encoding="utf-8").read())
    if not m:
        print("no prose found (all code/markup?)", file=sys.stderr); sys.exit(2)
    print(f"  words {m['words']}  sentences {m['sentences']}  "
          f"words/sentence {m['wps']:.1f}")
    print(f"  Flesch-Kincaid grade {m['grade']:.1f}  (~age {m['age']:.0f})  "
          f"reading-ease {m['ease']:.0f}")
    if m["grade"] < args.min:
        print(f"  WARN below grade {args.min:g}: may be over-simplified"); sys.exit(1)
    if m["grade"] > args.max:
        print(f"  FAIL above grade {args.max:g}: too hard for a 15-20yo; "
              f"shorten sentences, simpler words"); sys.exit(1)
    print(f"  PASS (band {args.min:g}-{args.max:g})")


if __name__ == "__main__":
    main()
