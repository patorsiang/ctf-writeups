#!/usr/bin/env python3
"""Thai readability gate for write-ups (WRITEUP.th.md). Companion to readability.py.

  ~/.venvs/thai/bin/python readability_th.py WRITEUP.th.md
  ~/.venvs/thai/bin/python readability_th.py --selftest

Needs pythainlp (in ~/.venvs/thai). There is no validated Thai Flesch-Kincaid with
published coefficients, so this reports measures + a pass band, not a school grade:
  long-sentence %   sentences > 15 words (sentence = chunk between Thai spaces / line
                    breaks; Thai has no full stop). Mean words/sentence is reported, not gated:
                    tiny chunks like "ทั้งนี้" drag the mean down and hide long sentences.
  syllables/word    pythainlp "dict" syllable engine, Thai words only
  rare-word %       Thai words outside the TNC corpus top-1000 by frequency (the
                    lexical-frequency idea from Thai readability research). TNC lacks tech
                    loanwords (โปรไฟล์), so expect ~20% even in plain tech Thai.
  joiners           sentences with > 2 clause joiners (และ แต่ จึง ซึ่ง ...)
English terms (Parser, Byte) and numbers count as words but not as rare/syllables.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from readability import strip_markdown  # noqa: E402  same markdown stripping as the EN gate

try:
    from pythainlp.corpus.tnc import word_freqs
    from pythainlp.tokenize import subword_tokenize, word_tokenize
except ImportError:
    sys.exit("pythainlp missing: run with ~/.venvs/thai/bin/python")

THAI = re.compile(r"[\u0E00-\u0E7F]")
JOINERS = {"และ", "แต่", "จึง", "ซึ่ง", "เพราะ", "ดังนั้น", "โดย", "หรือ", "แล้ว"}
COMMON_TOP_N = 1000
LONG = 15

# shortcut: band calibrated on 1 good file (hashgate WRITEUP.th.md) + synthetic bad text;
# re-tune with --min/--max flags once more Thai write-ups exist.
# calibration 2026-12-19: good = hashgate TH (long 9%, spw 1.23, rare 23%);
#                         stiff formal sample (long 43%, spw 1.92, rare 50%).
BAND = {"long": 20.0, "spw": 1.6, "rare": 35.0}

_common = None


def common_words():
    global _common
    if _common is None:
        ranked = sorted(word_freqs(), key=lambda kv: -kv[1])
        _common = {w for w, _ in ranked[:COMMON_TOP_N]}
    return _common


def sentences(text):
    out = []
    for line in strip_markdown(text).splitlines():
        # a space between two Thai characters ends a Thai sentence/clause
        for s in re.split(r"(?<=[\u0E00-\u0E7F])\s+(?=[\u0E00-\u0E7F])|[.!?]\s+", line):
            if THAI.search(s):
                out.append(s.strip())
    return out


def measure(text):
    common = common_words()
    sents = sentences(text)
    long = 0
    words = thai_words = syl = rare = 0
    heavy = []
    for s in sents:
        toks = [t for t in word_tokenize(s, keep_whitespace=False) if re.search(r"\w", t)]
        words += len(toks)
        long += len(toks) > LONG
        joins = sum(t in JOINERS for t in toks)
        if joins > 2 or len(toks) > 40:
            heavy.append((len(toks), joins, s))
        for t in toks:
            if THAI.search(t):
                thai_words += 1
                syl += len(subword_tokenize(t, engine="dict"))
                rare += t not in common
    n = max(len(sents), 1)
    tw = max(thai_words, 1)
    return {
        "sentences": len(sents), "words": words,
        "wps": words / n, "long": 100 * long / n, "spw": syl / tw, "rare": 100 * rare / tw, "heavy": heavy,
    }


def verdict(m, band):
    fails = []
    if m["long"] > band["long"]:
        fails.append(f"long sentences {m['long']:.0f}% > {band['long']}%")
    if m["spw"] > band["spw"]:
        fails.append(f"syllables/word {m['spw']:.2f} > {band['spw']}")
    if m["rare"] > band["rare"]:
        fails.append(f"rare words {m['rare']:.1f}% > {band['rare']}%")
    return fails


def selftest():
    easy = "แอปนี้มีช่องโหว่ IDOR Server ไม่ตรวจว่าใครเป็นเจ้าของข้อมูล เราจึงเปิดโปรไฟล์ของคนอื่นได้"
    hard = ("ทั้งนี้เนื่องด้วยกระบวนการพิสูจน์ตัวตนและการอนุญาตสิทธิ์ซึ่งมิได้มีการบูรณาการ"
            "อย่างเป็นระบบและยังขาดมาตรการกำกับดูแลเชิงนโยบายแต่ผู้พัฒนากลับมิได้ตระหนัก"
            "ถึงความจำเป็นจึงส่งผลให้เกิดช่องโหว่และความเสี่ยงอันมิอาจประมาณได้")
    stiff = ("อนึ่ง การดำเนินการตรวจสอบความถูกต้องของอัตลักษณ์ผู้ใช้งานมิได้มีการบูรณาการเข้ากับ"
             "กลไกการควบคุมการเข้าถึงทรัพยากรอย่างเป็นระบบ ส่งผลให้ผู้ประสงค์ร้ายสามารถอนุมาน"
             "ตัวระบุวัตถุและเข้าถึงข้อมูลอันพึงได้รับการปกป้อง")
    me, mh, ms = measure(easy), measure(hard), measure(stiff)
    assert not verdict(me, BAND), (me, verdict(me, BAND))
    assert verdict(mh, BAND) and mh["heavy"], mh     # run-on: flagged as HEAVY
    assert len(verdict(ms, BAND)) >= 2, ms          # formal register: fails on words, not length alone
    print("selftest PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--max-long", type=float, default=BAND["long"])
    ap.add_argument("--max-spw", type=float, default=BAND["spw"])
    ap.add_argument("--max-rare", type=float, default=BAND["rare"])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("file required")
    m = measure(open(a.file, encoding="utf-8").read())
    band = {"long": a.max_long, "spw": a.max_spw, "rare": a.max_rare}
    print(f"  sentences {m['sentences']}  words {m['words']}  words/sentence {m['wps']:.1f}  long (>{LONG}) {m['long']:.0f}%")
    print(f"  syllables/word {m['spw']:.2f}  rare words {m['rare']:.1f}%")
    for n, j, s in m["heavy"]:
        print(f"  HEAVY ({n} words, {j} joiners): {s[:70]}…")
    fails = verdict(m, band)
    print("  FAIL " + "; ".join(fails) if fails else "  PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
