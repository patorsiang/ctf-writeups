<!--
  OFFICIAL WRITE-UP — write this AFTER solving, from README.md's solve record.
-->

# User ID controlled by request parameter, with unpredictable user IDs — info disclosure → IDOR (Web, Apprentice)

**TL;DR:** The account page still trusts an `id` you send, but the id is now a random GUID you can't guess. The site leaks each user's GUID on their blog author page, so you read carlos's GUID there, then feed it to `/my-account?id=<guid>` to get his API key. Lesson: a hard-to-guess id is **not** access control.

## Words you need

- **IDOR:** reaching another user's data by changing an id in the request.
- **GUID:** a long random id like `e2099cbc-d47c-4ce4-8ccf-5be608ad2198` — not guessable by counting.
- **Information disclosure:** the site accidentally shows you a value you then reuse in an attack.
- **Chaining:** using one small leak (the GUID) to unlock a second bug (the IDOR).

## The setup

Log in as `wiener:peter`. The goal is carlos's **API key**. Same `id` swap as the basic IDOR lab —
but `/my-account?id=wiener` is now `/my-account?id=<random-guid>`. You can't just type "carlos";
you must first **find carlos's GUID** somewhere on the site.

## Step 1 — Realise the id is unguessable, then hunt the leak

The account page won't hand you another user's GUID. Ask instead: *where does the site show who
made something?* The **blog** does — every post names its author, and the author's name links to
their posts:

```text
<span id=blog-author><a href='/blogs?userId=e2099cbc-d47c-4ce4-8ccf-5be608ad2198'>carlos</a></span>
```

That `userId` **is** the GUID. Open carlos's posts (or any post he wrote) and read it from the link.

## Step 2 — Use the GUID in the IDOR

Now it's the basic lab again — swap the id for carlos's GUID, keep your own session:

```text
GET /my-account?id=e2099cbc-d47c-4ce4-8ccf-5be608ad2198
```

The response is carlos's account page: `Your API Key is: vXXMsV9…` (full 32-char token).
Submit it. Solved.

```mermaid
flowchart LR
    A[Log in as wiener] --> B["Blog posts show author +<br/>/blogs?userId=GUID"]
    B --> C["Read carlos's GUID"]
    C --> D["/my-account?id=carlos-GUID"]
    D --> E["carlos's API key"]
```

## Doing it with a script (reusable pattern)

Clicking authors one by one is slow. The reusable move is **scrape the id from the listing, then
IDOR it** — one loop over every post:

```python
# for each /post?postId=N, pull the author GUID out of the blog-author span
m = re.search(r"id=blog-author><a href='/blogs\?userId=([0-9a-f-]+)'>([^<]+)</a>", post_html)
authors[m.group(2)] = m.group(1)          # name -> GUID
# then: GET /my-account?id=authors["carlos"]  and read "API Key is: <key>"
```

Full version in [solve.py](solve.py) — it finds **all** user GUIDs (admin, wiener, carlos) in one run.

## Dead ends (so you don't repeat them)

- **Trying to guess or brute-force the GUID.** 122 bits of randomness — hopeless. The whole point
  is that the fix (random id) *looks* safe, so you stop attacking the id and start hunting where
  it leaks instead.

## What to take away

Making an id unguessable is **obscurity, not access control**. The server still never checks that
the id belongs to you — so the moment the id leaks anywhere (a blog, an email, an API response),
the IDOR is back. Real fix: check ownership on the server (*does the logged-in user own this
record?*), never rely on the id being secret.

## Flag

```text
carlos's API key, e.g. vXXMsV9… — a 32-char token on his account page (per-instance; resets)
```
