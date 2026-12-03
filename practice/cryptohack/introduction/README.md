# CryptoHack — Introduction

## Metadata

- Event: CryptoHack (practice, F-track)
- Link: https://cryptohack.org/courses/intro/
- Category: crypto
- Difficulty: Easy (intro)
- Status: Solved (encoding set; Encoding Challenge enc5 skipped)
- Started: 2026-12-03 19:01
- Taken: ~21 min
- Re-solve: due 2026-12-10 (F-track, hint 2 — redo the encoding set cold, no function names from me)
- Files: `great_snakes.py` (provided by CryptoHack, prints the flag when run)
- Skills Learned: bytes ↔ hex ↔ base64 ↔ big-int conversions, XOR basics, talking to a crypto service over a socket
- Hint level: 2 (direction — I was told which function to reach for on several)

## Problem Summary

The Introduction course is a warm-up: run provided Python, talk to a socket, and
convert between the four ways bytes get written down (raw, hex, base64, big
integer), plus a first taste of XOR. Each sub-challenge hands you data in one
form and asks for it in another; the converted value *is* the flag.

## My Guess

- I think it's ___ because ___
- Was I right?

## What I Did

- **Thought:** I think ___ because ___
  - **Tried:** I did ___
  - **Result:** I saw ___

## Key Idea

Bytes are bytes; hex, base64, and a big integer are just three ways to *write the
same bytes down*. Decoding is picking the right lens: `bytes.fromhex`,
`base64.b64encode`, `long_to_bytes`, `chr`/`ord`. XOR is the one that actually
*transforms* bytes, and because `a ^ k ^ k == a` it undoes itself with the same
key — the seed of every stream cipher.

## Solution Walkthrough

Safe to rerun. All flags redacted (public repo).

1. **Great Snakes** — run the provided script: `python3 great_snakes.py` → `crypto{z3n_0f_...}`.
2. **Network Attacks (nc-intro)** — connect to the socket, read the JSON prompt, send back the asked field → flag _(TODO: paste the redacted nc-intro flag; the one first logged was Great Snakes' by mistake)_.
3. **ASCII (enc1)** — list of ordinals → text: `bytes([99,114,...]).decode()` → `crypto{ASCII_...}`.
4. **Hex (enc2)** — `bytes.fromhex("6372...").decode()` → `crypto{You_will_be_working_with_hex_...}`.
5. **Base64 (enc3)** — hex in, base64 out: `base64.b64encode(bytes.fromhex("..."))` → `crypto/Base+64+...+Safe/`.
6. **Bytes and Big Integers (enc4)** — `long_to_bytes(115151...)` → `crypto{3nc0d1n6_...}`.
7. **XOR Starter** — XOR each char of `label` with 13: `xor(b"label", 13)` → `crypto{a...}`.

*(enc5 Encoding Challenge — a timed 100-round socket decoder — skipped; come back with a pwntools loop.)*

## Exploit / Script

No single script; short one-liners per challenge (see walkthrough). Python env:
`~/Dev/ctf-writeups/.venv` with `pwntools` + `pycryptodome`.

```python
from pwn import xor
from Crypto.Util.number import long_to_bytes, bytes_to_long
import base64
```

## Flag

Multiple (one per sub-challenge) — all redacted above, e.g. `crypto{3nc0d1n6_...}`.

## Lessons Learned

- hex / base64 / big-int are **notations for the same bytes**; converting is choosing the lens, not "decrypting".
- Keep the toolbox reflex: `bytes.fromhex`, `base64.b64encode/decode`, `long_to_bytes`/`bytes_to_long`, `chr`/`ord`.
- `b'...'` vs `'...'`: decoders give **bytes**; `.decode()` for a clean string.
- Run crypto challenges from the **venv** (`~/Dev/ctf-writeups/.venv/bin/python`), not system `python3` — that's where `Crypto`/`pwn` live.
- XOR is self-inverse with the same key (`a^k^k == a`).

## References

- CryptoHack Introduction course: https://cryptohack.org/courses/intro/
- pwntools `xor`, pycryptodome `Crypto.Util.number`.
