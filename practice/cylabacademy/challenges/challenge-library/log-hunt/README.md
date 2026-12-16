# Log Hunt

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: General Skills (misc)
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-16 17:34
- Completed: 2026-12-16 17:39 (5 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: [`download/server.log`](download/server.log)
- Skills Learned: searching a big log with `grep`, cutting text with `sed`, removing repeats while keeping the order

## Problem Summary

The challenge gives one file, `server.log`, which is a server log with 2,348 lines. The flag is hidden in it, split into pieces.

Source: [CyLab Academy: Log Hunt](https://learn.cylabacademy.org/library/527) (picoMini).

## First Observations

- `file server.log` says it is plain ASCII text, so it can be read and searched with normal text tools.
- Every line has a time, a level such as `INFO`, and a message.
- 2,348 lines is far too many to read by eye, so the job is to find the one keyword that matters.

## Solve Log

1. Look through the log and spot lines with the word `FLAGPART`.
2. Search for it: `grep FLAGPART server.log`.
3. That gives 27 lines, each holding one piece of the flag, but every piece shows up several times.
4. Keep the first copy of each piece, in the order they appear, and join them together.

```text
[1990-08-09 10:00:10] INFO FLAGPART: academy{us3_
[1990-08-09 10:02:55] INFO FLAGPART: y0urlinux_
[1990-08-09 10:05:54] INFO FLAGPART: sk1lls_
[1990-08-09 10:05:55] INFO FLAGPART: sk1lls_
...
```

| Piece | Times it appears |
| --- | --- |
| `academy{us3_` | 7 |
| `y0urlinux_` | 6 |
| `sk1lls_` | 5 |
| `cedfa5fb}` | 9 |

## One-Line Solution

```sh
grep FLAGPART server.log | sed 's/.*FLAGPART: *//' | awk '!seen[$0]++' | tr -d '\n'
# academy{us3_y0urlinux_sk1lls_cedfa5fb}
```

| Part | What it does |
| --- | --- |
| `grep FLAGPART server.log` | Keeps only the lines that contain the keyword. |
| `sed 's/.*FLAGPART: *//'` | Cuts off everything up to and including `FLAGPART:` and the spaces after it. |
| `awk '!seen[$0]++'` | Keeps the first copy of each line and drops the repeats, without changing the order. |
| `tr -d '\n'` | Deletes the line breaks, so the pieces join into one line. |

`sort -u` would also remove the repeats, but it sorts the lines into alphabetical order, which would mix up the pieces. `awk '!seen[$0]++'` keeps them in the order the log wrote them.

```mermaid
flowchart LR
    A["server.log<br/>2,348 lines"] --> B["grep FLAGPART<br/>27 lines"]
    B --> C["sed<br/>pieces only"]
    C --> D["awk<br/>4 unique pieces"]
    D --> E["tr -d<br/>one line"]
    E --> F["academy{...}"]
```

## Useful Log Commands

| Command | Use it to |
| --- | --- |
| `grep -i word file` | Find lines with a word, ignoring capitals. |
| `grep -c word file` | Count the matching lines. |
| `grep -v word file` | Hide the lines with a word, to remove noise. |
| `cut -d' ' -f3 file \| sort \| uniq -c \| sort -rn` | Count how often each value appears in column 3, such as the log level. |
| `head`, `tail`, `less` | Look at the start, the end, or scroll through the file. |

## Hints Used

None.

## Flag

```text
academy{us3_y0urlinux_sk1lls_cedfa5fb}
```

## Lessons Learned

- Never read a big log line by line, and look for the keyword that marks what matters instead.
- Flags can be split into pieces and repeated, so remove the repeats but keep the original order.
- `sort -u` changes the order, while `awk '!seen[$0]++'` keeps it.
