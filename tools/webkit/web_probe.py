#!/usr/bin/env python3
"""Session-keeping HTTP harness for web CTF. Stdlib only, no pip install.

  python3 web_probe.py get  URL [--show]
  python3 web_probe.py post URL --data 'a=1&b=2' [--show]
  python3 web_probe.py raw  request.txt [--http]        # replay a raw HTTP request
  python3 web_probe.py diff URL1 URL2                   # compare two responses
  python3 web_probe.py idor 'https://t/api/user/FUZZ' --range 1-20
  python3 web_probe.py fuzz URL --param id --payloads sqli [--method POST]
  python3 web_probe.py --selftest

Global: --cookie 'k=v; k2=v2'  --header 'K: V' (repeatable)  --proxy http://127.0.0.1:8080
        --no-redirect  --insecure
'raw' lets you copy a request from the browser Network tab / Burp, tweak the
file, and replay it with your session + a Burp proxy.
"""
import argparse
import difflib
import os
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from payloads import PAYLOADS  # noqa: E402

UA = "webkit/1.0"  # generic client id: never leak who is running this


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def build_opener(proxy=None, follow=True, insecure=False):
    handlers = [urllib.request.HTTPCookieProcessor()]  # keeps cookies across calls
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    if insecure:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        handlers.append(urllib.request.HTTPSHandler(context=ctx))
    if not follow:
        handlers.append(_NoRedirect())
    return urllib.request.build_opener(*handlers)


def do(opener, method, url, headers, data=None):
    hdrs = {"User-Agent": UA}
    hdrs.update(headers)
    body = data.encode() if isinstance(data, str) else data
    req = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    try:
        resp = opener.open(req, timeout=15)
    except urllib.error.HTTPError as e:
        resp = e  # 3xx/4xx/5xx still carry a body
    raw = resp.read()
    return resp.code, dict(resp.headers), raw


def parse_raw(path, force_http):
    data = open(path, "rb").read()
    head, sep, body = data.partition(b"\r\n\r\n")
    if not sep:
        head, sep, body = data.partition(b"\n\n")
    lines = head.replace(b"\r\n", b"\n").split(b"\n")
    method, target, _ = (lines[0].decode().split(" ", 2) + ["", ""])[:3]
    headers = {}
    for line in lines[1:]:
        if b":" in line:
            k, _, v = line.partition(b":")
            headers[k.decode().strip()] = v.decode().strip()
    host = headers.get("Host", "")
    if target.startswith("http"):
        url = target
    else:
        scheme = "http" if force_http else "https"
        url = f"{scheme}://{host}{target}"
    headers.pop("Content-Length", None)  # urllib recomputes it
    return method or "GET", url, headers, (body or None)


def summarize(code, hdrs, raw, show):
    print(f"  {code}  {len(raw)} bytes  {hdrs.get('Content-Type','')}")
    loc = hdrs.get("Location")
    if loc:
        print(f"  -> Location: {loc}")
    if show:
        print(raw.decode("utf-8", "replace"))


def cmd_diff(opener, headers, a, b):
    ca, _, ra = do(opener, "GET", a, headers)
    cb, _, rb = do(opener, "GET", b, headers)
    print(f"A {a}: {ca} {len(ra)}b")
    print(f"B {b}: {cb} {len(rb)}b")
    da = ra.decode("utf-8", "replace").splitlines()
    db = rb.decode("utf-8", "replace").splitlines()
    diff = list(difflib.unified_diff(da, db, "A", "B", lineterm=""))
    print("\n".join(diff[:200]) or "  (bodies identical)")


def cmd_idor(opener, headers, template, rng):
    lo, _, hi = rng.partition("-")
    lo, hi = int(lo), int(hi or lo)
    base = None
    for i in range(lo, hi + 1):
        url = template.replace("FUZZ", str(i))
        code, _, raw = do(opener, "GET", url, headers)
        flag = ""
        if base is None:
            base = len(raw)
        elif code == 200 and abs(len(raw) - base) > 30:
            flag = "  <- size differs"
        print(f"  id={i:<6} {code}  {len(raw):>7}b{flag}")


def cmd_fuzz(opener, headers, url, param, cat, method):
    if cat not in PAYLOADS:
        print(f"no payload category {cat}; have: {', '.join(PAYLOADS)}", file=sys.stderr)
        sys.exit(2)
    def send(val):
        if method == "GET":
            u = url + ("&" if "?" in url else "?") + urllib.parse.urlencode({param: val})
            return do(opener, "GET", u, headers)
        return do(opener, "POST", url,
                  {**headers, "Content-Type": "application/x-www-form-urlencoded"},
                  urllib.parse.urlencode({param: val}))
    bcode, _, braw = send("ctf_probe_baseline")
    print(f"  baseline: {bcode} {len(braw)}b")
    errs = (b"SQL", b"syntax", b"error", b"exception", b"Traceback", b"49")
    for pl in PAYLOADS[cat]:
        if pl.startswith("#"):
            continue
        code, _, raw = send(pl)
        hits = [e.decode() for e in errs if e.lower() in raw.lower()]
        note = ""
        if code != bcode:
            note += f"  status {bcode}->{code}"
        if abs(len(raw) - len(braw)) > 30:
            note += f"  len {len(braw)}->{len(raw)}"
        if hits:
            note += "  hits:" + ",".join(hits)
        print(f"  {pl[:40]:<42} {code} {len(raw):>6}b{note or '  (no change)'}")


def _selftest():
    import tempfile
    sample = (b"POST /login HTTP/1.1\r\nHost: t.example\r\n"
              b"Cookie: s=abc\r\nContent-Length: 7\r\n\r\nuser=x")
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(sample)
        path = f.name
    method, url, headers, body = parse_raw(path, force_http=False)
    os.unlink(path)
    assert method == "POST", method
    assert url == "https://t.example/login", url
    assert headers["Cookie"] == "s=abc"
    assert "Content-Length" not in headers
    assert body == b"user=x", body
    assert "sqli" in PAYLOADS
    print("web_probe selftest OK")


def main():
    ap = argparse.ArgumentParser(description="session HTTP harness for web CTF")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--cookie")
    ap.add_argument("--header", action="append", default=[])
    ap.add_argument("--proxy")
    ap.add_argument("--no-redirect", action="store_true")
    ap.add_argument("--insecure", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    g = sub.add_parser("get"); g.add_argument("url"); g.add_argument("--show", action="store_true")
    p = sub.add_parser("post"); p.add_argument("url"); p.add_argument("--data", default="")
    p.add_argument("--show", action="store_true")
    r = sub.add_parser("raw"); r.add_argument("file"); r.add_argument("--http", action="store_true")
    r.add_argument("--show", action="store_true")
    d = sub.add_parser("diff"); d.add_argument("url1"); d.add_argument("url2")
    i = sub.add_parser("idor"); i.add_argument("template"); i.add_argument("--range", required=True)
    z = sub.add_parser("fuzz"); z.add_argument("url"); z.add_argument("--param", required=True)
    z.add_argument("--payloads", required=True); z.add_argument("--method", default="GET")
    args = ap.parse_args()

    if args.selftest:
        _selftest(); return

    headers = {}
    if args.cookie:
        headers["Cookie"] = args.cookie
    for h in args.header:
        k, _, v = h.partition(":")
        headers[k.strip()] = v.strip()
    opener = build_opener(args.proxy, follow=not args.no_redirect, insecure=args.insecure)

    if args.cmd == "get":
        summarize(*do(opener, "GET", args.url, headers), args.show)
    elif args.cmd == "post":
        summarize(*do(opener, "POST", args.url,
                      {**headers, "Content-Type": "application/x-www-form-urlencoded"},
                      args.data), args.show)
    elif args.cmd == "raw":
        method, url, h2, body = parse_raw(args.file, args.http)
        h2.update(headers)
        print(f"  {method} {url}")
        summarize(*do(opener, method, url, h2, body), args.show)
    elif args.cmd == "diff":
        cmd_diff(opener, headers, args.url1, args.url2)
    elif args.cmd == "idor":
        cmd_idor(opener, headers, args.template, args.range)
    elif args.cmd == "fuzz":
        cmd_fuzz(opener, headers, args.url, args.param, args.payloads, args.method.upper())
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
