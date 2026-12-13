# webkit — offline web-CTF kit

Three stdlib-only scripts for the no-AI proctored final. **No `pip install`** —
runs on any Python 3.9+, including a locked-down exam box.

| Script | Does |
| --- | --- |
| `web_probe.py` | Keeps a session (cookies), replays raw requests, diffs responses, sweeps IDOR ids, fuzzes a param with payloads |
| `jwtcookie.py` | Decode/forge JWTs, decode flask/base64 session cookies |
| `payloads.py` | Offline payload cheat-sheet (print or import) |

Every script has `--selftest` (offline) and `-h`. When stuck, run `-h` first.

```bash
cd ~/Dev/ctf-writeups/tools/webkit
python3 web_probe.py --selftest && python3 jwtcookie.py --selftest && python3 payloads.py --selftest
```

---

## The 3 moves you'll actually make

### 1. Poke a page while staying logged in

```bash
# grab your session cookie from the browser (DevTools > Application > Cookies), then:
python3 web_probe.py --cookie 'session=eyJ...' get  https://TARGET/admin --show
python3 web_probe.py --cookie 'session=eyJ...' post https://TARGET/login --data 'user=admin&pass=x'
```

Output line: `STATUS  BYTES  content-type`. A size or status change is the signal.

### 2. IDOR — walk an id range

```bash
# put FUZZ where the id goes; it flags rows whose size differs from the first
python3 web_probe.py --cookie 'session=...' idor 'https://TARGET/api/user/FUZZ' --range 1-30
```

If ids are UUIDs/unpredictable, IDOR-by-sweep won't work — look for a leaked id
in another response instead (`payloads.py idor` lists the tricks).

### 3. Is a param injectable?

```bash
python3 web_probe.py fuzz 'https://TARGET/search' --param q --payloads sqli
python3 web_probe.py fuzz 'https://TARGET/profile' --param name --payloads ssti --method POST
```

Sends a baseline then each payload; flags status change, size change, or error
strings (`SQL`, `syntax`, `49`, …). `49` showing for `{{7*7}}` = SSTI.

---

## Auth / JWT / cookies

```bash
python3 jwtcookie.py jwt   'eyJhbGc...'                     # read it
python3 jwtcookie.py forge 'eyJhbGc...' --set role=admin    # alg=none bypass (no sig)
python3 jwtcookie.py forge 'eyJhbGc...' --set role=admin --alg HS256 --secret s3cr3t
python3 jwtcookie.py cookie '.eJyrVi...'                    # flask session cookie
```

- `--set k=v` types values: `role=admin` is a string, `admin=true`/`id=2` become
  bool/int automatically.
- `forge` with `--alg none` strips the signature — the classic "server trusts
  alg" bypass. For HS256 you need the secret (crack it: `hashcat -m 16500`).

## Replay a request from the browser / Burp

Copy the raw request (DevTools Network > right-click > Copy > Copy as … , or Burp),
save to `req.txt`, tweak it, replay:

```bash
python3 web_probe.py raw req.txt --show
python3 web_probe.py --proxy http://127.0.0.1:8080 raw req.txt   # send through Burp
```

`req.txt` is a normal HTTP request:

```
GET /api/user/2 HTTP/1.1
Host: TARGET
Cookie: session=abc

```

(scheme defaults to https; add `--http` for plain http. Blank line before any body.)

## Global flags (any `web_probe.py` command)

| Flag | Use |
| --- | --- |
| `--cookie 'k=v; k2=v2'` | send a session |
| `--header 'X-Role: admin'` | add a header (repeatable) |
| `--proxy http://127.0.0.1:8080` | route through Burp to see/edit traffic |
| `--no-redirect` | see the 302 itself (login flows, open-redirect) |
| `--insecure` | self-signed TLS (local CTF boxes) |

## Payload cheat-sheet

```bash
python3 payloads.py              # list categories
python3 payloads.py ssti         # print one set
```

Categories: `sqli`, `sqli-oracle`, `ssti`, `xss`, `lfi`, `cmdi`, `nosqli`,
`idor`, `auth`. These are starting points — context picks the line.

---

## Limits (known shortcuts)

- `fuzz`/`idor` flag on response **size & status**, not semantics — eyeball the
  hit with `get --show`. Threshold is 30 bytes; tune in the source if a target is
  noisy.
- `raw` replay is a simple parser: one request, no chunked-encoding, no HTTP/2.
  Good enough for jeopardy targets.
- `jwtcookie forge` only signs `none` and `HS256`. RS256/ES256 need a key.
- No async / no threads: it's one request at a time. Fine for jeopardy, not for
  rate-limited brute force.
