# Matryoshka doll

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: Forensics, used as the ai-iot stand-in drill (the `binwalk` workflow)
- Difficulty: Medium on CyLab
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-19 14:14
- Completed: 2026-12-19 14:37 (23 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: [`download/dolls.jpg`](download/dolls.jpg), [`solve.py`](solve.py)
- Skills Learned: spotting a fake file extension, finding files hidden inside files with `binwalk`, extracting an appended ZIP, scripting a repeated unpack

## Problem Summary

The challenge gives one picture of Russian nesting dolls, `dolls.jpg`. Like the dolls, the file has more files hidden inside it, one inside the next.

Source: [CyLab Academy: Matryoshka doll](https://learn.cylabacademy.org/library/129) (picoCTF 2021).

## First Observations

- `file` says it is a `PNG image`, even though the name ends in `.jpg`. `file` reads the first bytes of the file, so the name cannot fool it.
- The file is 651,611 bytes, which is big for a 594 × 1104 picture.

## Solve Log

1. `binwalk dolls.jpg` finds two things: a PNG at offset 0, and a ZIP at offset 272,492.
2. `binwalk -e dolls.jpg` cuts out the ZIP but cannot open it, because it calls `7z`, which is not installed.
3. `unzip dolls.jpg -d unpacked` works instead. It warns about `272492 extra bytes at beginning`, which is the PNG, and pulls out `base_images/2_c.jpg`.
4. `file` and `binwalk` on `2_c.jpg` show the same pattern again: a PNG with a ZIP on the end.
5. The same steps repeat, so [`solve.py`](solve.py) does them in a loop until a file is no longer a ZIP.
6. The last layer holds `flag.txt`, which contains the flag.

## The Layers

Each picture is a PNG with a ZIP stuck on the end, and each ZIP holds the next picture.

| Layer | File | Size (bytes) | ZIP starts at |
| --- | --- | --- | --- |
| 1 | `dolls.jpg` | 651,611 | 272,492 |
| 2 | `base_images/2_c.jpg` | 383,919 | 187,707 |
| 3 | `base_images/3_c.jpg` | 201,426 | 123,606 |
| 4 | `base_images/4_c.jpg` | 79,786 | 79,578 |
| 5 | `flag.txt` | 42 | (not a ZIP, so the loop stops) |

```mermaid
flowchart LR
    A["dolls.jpg<br/>PNG + ZIP"] -->|unzip| B["2_c.jpg<br/>PNG + ZIP"]
    B -->|unzip| C["3_c.jpg<br/>PNG + ZIP"]
    C -->|unzip| D["4_c.jpg<br/>PNG + ZIP"]
    D -->|unzip| E["flag.txt"]
```

## Why the ZIP Stays Hidden

- A PNG ends with a fixed marker, so image viewers stop reading there and show a normal picture.
- A ZIP is read from its **end**, where its table of contents sits. So a ZIP still works even when other data comes before it.
- That is why `unzip` and Python's `zipfile` can open `dolls.jpg` directly, and why `binwalk` is the tool that shows both parts.

## The Script

```python
while zipfile.is_zipfile(current):  # stop when there is no ZIP left inside
    out = Path(f"download/layer{layer}")
    with zipfile.ZipFile(current) as z:
        z.extractall(out)
        inner = z.namelist()[0]
    current = out / inner
    layer += 1
```

| Part of the loop | Here |
| --- | --- |
| Start | `dolls.jpg` |
| Each time | Unpack the current file into its own `layerN` folder, then move to the file inside |
| Stop | When the current file is not a ZIP any more |

Run it from this folder with `python3 solve.py`.

## Hints Used

| Hint | Level | Counted? |
| --- | --- | --- |
| Reading the `file` and `binwalk` output | Tool help | No |
| Using `unzip` when `binwalk -e` failed for lack of `7z` | Tool help | No |
| How to write the unpack loop in `solve.py` | Programming help (the pattern was found unaided) | No |

## Lessons Learned

- Trust `file`, not the file name, because the name can lie.
- If a file is bigger than it should be, run `binwalk` to look for hidden parts.
- Treat each file you extract as a new start, and run `file` and `binwalk` on it again.
- If you are typing the same steps over and over, write a loop.
- `binwalk -e` needs helper tools such as `7z`, so check them before an event.
- Real firmware works the same way: one update file holds a bootloader, a kernel and a filesystem, and `binwalk` is how researchers unpack it.

## Flag

`academy{27e871660a6a91f3f71067dbdfe36e8f}`
