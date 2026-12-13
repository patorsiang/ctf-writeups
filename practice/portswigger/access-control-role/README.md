# User role controlled by request parameter — Web / Access Control, Apprentice — **SOLVED** · solved by: you (no AI)

- **Link:** <https://portswigger.net/web-security/access-control/lab-user-role-controlled-by-request-parameter>
- **Goal:** log in as `wiener:peter`, reach the **admin panel**, delete user **carlos**.
- Full teaching write-up: [WRITEUP.md](WRITEUP.md) · scripted solve: [solve.py](solve.py) / [solve.ipynb](solve.ipynb)

## My Guess
<!-- yours only -->

The question hinted at "a forgeable cookie", so before poking I figured the bug was a value
in my own cookie I could tamper with — probably some admin/role flag I'd flip to get in.

## What I Did
<!-- yours, in your own words -->

1. The question hinted at "a forgeable cookie", so I looked at my cookies.
2. Found `Admin=false` in the session cookies.
3. Changed `Admin=false` → `Admin=true` and reloaded — the admin panel appeared.
4. From the panel, `GET /admin/delete?username=carlos` deleted carlos. Solved.

Open question: my delete request showed `Admin=false` in the cookie — need to check whether
`/admin/delete` actually re-checks `Admin=true`, or only the `/admin` panel is gated.

Tooling: solved in Burp (my usual). Redid the same solve scripted (`solve.py` / `solve.ipynb`):
log in for the session, forge `Admin=true` into the cookie jar, open `/admin`, delete carlos.
