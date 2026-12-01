# Scan Surprise

## Metadata

- Platform: CyLab Academy
- Link: https://learn.cylabacademy.org/library/444
- Learning Path: none (Challenge Library)
- Category: forensics
- Difficulty: Easy
- Status: Solved
- Started: 2026-12-01
- Completed: 2026-12-01
- Re-solve: n/a (F-track, hint level 1)
- Files: `challenge.zip` (downloaded, not used; not committed: `*.zip` is gitignored), instance over SSH
- Skills Learned: identify a file by content (`file`), decode a QR code

## My Guess

- No guess. I just followed the flow.

## What I Did

1. I downloaded `challenge.zip`, but I did not use it.
2. I connected to the instance (`ssh -p 35161 ctf-player@chatelaine.cylabacademy.net`).
3. I met the QR code.
4. I scanned it.
5. I got the flag.

## Key Idea

Data can be hidden in a QR code. Check what a file really is with `file`.

## Result

- Solved: yes
- Time taken: ~13 min (estimated from the 16:30 download to the ~16:43 flag; no timer)
- AI: no
- Hint level: 1 (category nudge, then the general `file` → open method)

## Flag

`academy{p33k_@_b00_…}` (redacted: public repo)

## Lessons Learned

- `zbarimg file.png` decodes a QR code from the command line.
- Answer `yes` to the SSH host-key prompt in a real terminal when you trust the host, rather than leaving it unanswered in a non-interactive shell.
- Quishing means QR-code phishing in the real world.
