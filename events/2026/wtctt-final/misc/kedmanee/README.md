# Kedmanee

> **Written after the competition, with Claude (AI).**

## Metadata

- Event: Women Thailand Cyber Top Talent 2026, final
- Category: Misc
- Status: Written after the event
- Files: [`solve.py`](solve.py), [`message.txt`](message.txt)

## Problem Summary

The challenge gives one line of Thai characters that makes no sense:

```text
้ำั ร กรก ระ ฟเฟรื หนพพั ะ้ำ ดสฟเ รห "ธฉธธ/จ/ุฐา-กทภื--๘ๅห๘ืจะ๘ภ๘แๅย้-พ๘ๅะ๘ๅห๘้จทำ,
```

## TL;DR

Someone typed an English message while the Thai keyboard was switched on. Replace each Thai character with the English character on the same key, and the message becomes readable.

## Words You Need

- **Keyboard layout:** the map that decides which character each key types.
- **Kedmanee:** the standard Thai keyboard layout.
- **Shift:** gives each key a second character, so the map needs two parts.

## Steps

```mermaid
flowchart LR
    key["Press the D key"] --> thai["Thai layout is on"]
    key --> english["English layout is on"]
    thai --> thaichar["You get ก"]
    english --> englishchar["You get d"]
```

### 1. Notice the clues

The name of the challenge is the first clue, because Kedmanee is the standard Thai layout. The second clue is the text itself, which has short groups of characters with spaces between them, like English words. Thai does not normally put a space between every word.

### 2. Write down both layouts

List the characters of both layouts in the same key order. Do this once for the plain keys, and again for the same keys with Shift.

### 3. Swap the characters

Python can replace all the characters in one step with `str.translate`:

```text
$ python3 solve.py message.txt
hey i did it again sorry the flag is WTCTT2026{k3dm4n33_1s_n0t_4_c1ph3r_1t_1s_h0me}
```

## Flag

`WTCTT2026{k3dm4n33_1s_n0t_4_c1ph3r_1t_1s_h0me}`

## Takeaway

This is not encryption, because there is no secret key. When text looks random but still has groups that look like words, check for the wrong keyboard layout first.
