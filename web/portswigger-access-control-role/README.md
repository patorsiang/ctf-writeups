<!--
  COPY THIS FOLDER PER CHALLENGE:
    cp -r ~/Dev/ctf-training/_challenge-template <dest>/<challenge-name>
  dest = events/<event>/   competition (private until the publish gate)
         ~/Dev/ctf-writeups/<cat>/   practice

  TWO FILES, TWO JOBS:
  - README.md  (this)  = ONE shared working + solve record. Every AI (claude, codex,
    anyone else) appends here and tags its entries — so work pools, never scatters.
  - WRITEUP.md         = official beginner-standard teaching write-up. Polished, on solve.

  ONE PATTERN, TWO MODES (same two files; only who fills README changes):
  - No-AI (final prep / F-track): YOU solve and fill README — My Guess, What I Did. The
    AI-solve sections (Analyse..Try) stay empty. Solo + easy + one-shot -> WRITEUP alone
    is enough; keep README only when a working log or your guess/notes add value.
  - AI-allowed (qualifier / Q-track): Codex drives all steps into README (tagged),
    Claude verifies the flag. You still own My Guess / What I Did either way.

  THE METHOD (work AND record it in this order): Question -> Analyse -> Research -> Plan -> Try.
  In Plan, list EVERY viable approach, not just the first; in Try, work them and record which
  succeed. Keep every path here. WRITEUP distils the one cleanest.
  Append as you go, before any handoff or stop. Tag entries: (claude)/(codex).

  THE LOOP + EXITS: each Try states a hypothesis (if X then Y); a Try that teaches nothing ->
  change the Plan, don't repeat it. Loop Try -> Analyse while you keep learning. Exit ONLY on:
  (a) flag -> write WRITEUP; (b) timebox -> PARK, writing "current state + what's next" so it
  resumes. Timebox: 10 min no new info -> step back to Analyse; 2 full loops stuck -> park.

  SOLVING BY AI (only where AI is allowed — the qualifier, NOT the no-AI final):
  Codex runs ALL steps first — Question -> Analyse -> Research -> Plan -> Try. Claude sets up
  the dir + any harness/oracle, kicks it off (codex exec -C <dir> -s workspace-write), and has
  Codex append its (codex) entries here and self-validate.
  Claude ALWAYS re-runs to verify the flag against the target (Codex output is a claim, not a
  flag) — that part is never delegated. Claude covers every FALL: owns offensive pwn (Codex
  refuses it), and takes over if Codex's cyber-filter aborts or it stalls — finish the solver,
  never re-prompt Codex to dodge a safeguard. (If auto-mode blocks Claude from launching codex
  exec, the user runs it with a ! line.)
-->

# User role controlled by request parameter — Web / Access Control, Apprentice   <!-- add: **SOLVED** · solved by: you|claude|codex -->

- **Link:** <https://portswigger.net/web-security/access-control/lab-user-role-controlled-by-request-parameter>
- **Goal / "flag":** log in as `wiener:peter`, reach the **admin panel**, and delete user **carlos**.

## My Guess
<!-- yours only — the AI never writes here. What you think the approach is BEFORE poking. -->

The question hinted at "a forgeable cookie", so before poking I figured the bug was a value
in my own cookie I could tamper with — probably some admin/role flag I'd flip to get in.

## What I Did
<!-- yours only. Your running log in your own words. -->

1. The question hinted at "a forgeable cookie", so I looked at my cookies.
2. Found `Admin=false` in the session cookies.
3. Changed `Admin=false` → `Admin=true` and reloaded — the admin panel appeared.
4. From the panel, `GET /admin/delete?username=carlos` deleted carlos. Solved.

Open question: my delete request showed `Admin=false` in the cookie — need to check whether
`/admin/delete` actually re-checks `Admin=true`, or only the `/admin` panel is gated.

Tooling: solved in Burp (my usual). Want to redo the same solve with the webkit script next.

---
<!-- SHARED AI solve record. Every agent appends and tags its lines: (claude) / (codex).
     Follow the five steps in order; keep it terse and factual. -->

## Question
<!-- the prompt as given + files/creds/endpoints provided. Paste it so it's not lost. -->
PortSwigger lab (Apprentice). "This lab has an access control vulnerability where the user
role is controlled by a request parameter. To solve the lab, access the admin panel and use
it to delete the user carlos." Log in with `wiener:peter`.


## Analyse
<!-- what we understand: category, likely vuln, what the target does, observations. -->


## Research
<!-- external lookups that mattered: CVE, docs, technique name, a link. One line each. -->


## Plan
<!-- list EVERY viable approach (A, B, C...), each a line; rank by effort/likelihood. -->


## Try
<!-- attempts in order, per approach: hypothesis -> command -> expected vs actual.
     Mark each WORKS / dead end. Record ALL that work, not just the first. -->



## Artifacts
<!-- solver file names, decoded blobs, and exactly where the flag finally came from. -->
