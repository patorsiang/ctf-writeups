# User ID controlled by request parameter, with unpredictable user IDs — Web / Access Control, Apprentice — **SOLVED** · solved by: you (no AI, hint 1) · **re-solved 2026-12-19: hint 0, 4 min**

- **Link:** <https://portswigger.net/web-security/access-control/lab-user-id-controlled-by-request-parameter-with-unpredictable-user-ids>
- **Goal:** log in as `wiener:peter`, find **carlos**'s user id (a GUID), read his **API key**, submit it.
- Full teaching write-up: [WRITEUP.md](WRITEUP.md) · automated solve: [solve.py](solve.py)

## My Guess
<!-- yours only -->

I had no guess before poking — I took a hint instead (so this wasn't my own call):

> **Hint 1 (from Claude, not me):** the account page won't leak another user's GUID. Look
> where the site shows *who made content* — e.g. a blog post's author. That's where the id leaks.

Next time: on the final there's no hint, so I need to reach this myself — "unguessable id →
hunt where it leaks" is the pattern to remember.

## What I Did
<!-- yours, in your own words -->

1. Same `id` swap as lab 1 — but the id is a random GUID now, so I needed carlos's first.
2. Took a nudge: the leak isn't on the account page, it's wherever the site shows who made
   content. Looked at the blog.
3. Clicked blog post authors one by one. Carlos's author page URL exposed his GUID:
   `/blogs?userId=e2099cbc-d47c-4ce4-8ccf-5be608ad2198`.
4. Put that GUID into `/my-account?id=<guid>` → carlos's account page → API key. Submitted → solved.

Reflection: clicking authors one by one was slow. Turned it into `solve.py` — logs in, scrapes
every post's author GUID in one loop, picks carlos, reads the key. One command instead of 10 clicks.
That's the Burp → script shift I'm practising.

## Re-solve — 2026-12-19
<!-- (claude) record only; the notes below are the user's own, as written in chat -->

- **Track:** F (no AI) · **box:** 30 min · **taken:** 4 min (15:23 → 15:27) · **hint:** 0
- **Result:** API key accepted. Found the leak unaided this time.

Your notes from the run:

1. Go to `/login`, log in as `wiener:peter`.
2. Goal: carlos's API key, reached through his GUID.
3. Find his GUID from his blog post (`/post?postId=6`) → author link
   `/blogs?userId=<carlos's GUID>`.
4. Put the GUID into the account page → `Your username is: carlos` and his API key.

```mermaid
flowchart LR
    A[Blog post] -->|author link| B["/blogs?userId=GUID"]
    B -->|copy GUID| C["/my-account?id=GUID"]
    C --> D[carlos's API key]
```
