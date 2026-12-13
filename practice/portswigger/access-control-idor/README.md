# User ID controlled by request parameter — Web / Access Control, Apprentice — **SOLVED** · solved by: you (no AI)

- **Link:** <https://portswigger.net/web-security/access-control/lab-user-id-controlled-by-request-parameter>
- **Goal:** log in as `wiener:peter`, obtain **carlos**'s API key, submit it.
- Full teaching write-up: [WRITEUP.md](WRITEUP.md)

## My Guess
<!-- yours only -->

First thought: it's about a parameter — probably an `id` in the URL — that I'd have to change to get the answer.

## What I Did
<!-- yours, in your own words -->

1. Logged in (`wiener:peter`) via Burp.
2. Noticed the account page URL carried the identity in a parameter: `/my-account?id=wiener`.
3. Changed `id=wiener` → `id=carlos` and got carlos's API key. Submitted it → solved.

Tooling: solved by hand in Burp Repeater. Tried replaying the login POST in Repeater first — hit `Invalid CSRF token` (cookie/token mismatch), so reused the already-logged-in browser session instead.
