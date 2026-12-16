# ASCII FTW

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 2); accepted on CyLab
- Started: 2026-12-16 10:15
- Completed: 2026-12-16 10:41 (26 min, inside the 30 min box)
- Re-solve: due 2026-12-23
- Files: [`download/asciiftw`](download/asciiftw), [`solve.py`](solve.py)
- Skills Learned: reading `movb` lines as characters, ASCII codes in hex, PIE load addresses

## Problem Summary

The challenge says the program has built the flag out of hex ASCII values. Find those values in the code and turn them back into text.

Source: [CyLab Academy: ASCII FTW](https://learn.cylabacademy.org/learning-paths/2/35).

## First Observations

- `file` says this is a **PIE** program, so the addresses that `disassemble` shows before running are not the real ones at run time.
- `main` has a long run of 31 lines that look almost the same, each writing one byte into the next slot of a local buffer.

```text
0x0000000000001184 <+27>:    movb   $0x61,-0x30(%rbp)
0x0000000000001188 <+31>:    movb   $0x63,-0x2f(%rbp)
0x000000000000118c <+35>:    movb   $0x61,-0x2e(%rbp)
...
0x00000000000011fc <+147>:   movb   $0x7d,-0x12(%rbp)
```

## Solve Log

1. Show `main` statically:

   ```text
   gdb-multiarch asciiftw
   (gdb) disassemble main
   ```

2. Run it under qemu, stop at `main` by name, and look at the real addresses:

   ```text
   (gdb) break main
   Breakpoint 1 at 0x555555557171
   (gdb) c
   (gdb) disassemble main
   ```

3. Convert the first value to a character to test the idea:

   ```sh
   python3 -c "print(chr(0x61))"
   ```

   It printed `a`, the first letter of `academy{`.

4. Copy all 31 values from the `movb` lines into [`solve.py`](solve.py) and print each one as a character:

   ```python
   for ch in [0x61, 0x63, 0x61, 0x64, ..., 0x7d]:
       print(chr(ch), end="")
   ```

   It printed `academy{ASCII_IS_EASY_FD7C0181}`.

## What Each Command Means

| Piece | Meaning |
| --- | --- |
| `movb $0x61,-0x30(%rbp)` | **Mov**e one **b**yte, the value `0x61`, into the local buffer at `rbp - 0x30` (AT&T syntax). |
| `chr(0x61)` | Python turns a number into the character with that ASCII code. |
| `print(..., end="")` | Prints without a new line, so the characters join into one string. |
| `break main` | Stops at `main` by name, so gdb works out the real address of a PIE program. |
| `x/s $rbp-0x30` | Would show the buffer as text in one step, after the last `movb` has run. |

## Key Idea: Hex ASCII

Every character has a number, its ASCII code. The program stores the flag one character at a time as those numbers, so the flag never appears as plain text in the file.

| Hex range | Characters | Anchor |
| --- | --- | --- |
| `0x30`–`0x39` | `0`–`9` | `0x30` = `0` |
| `0x41`–`0x5a` | `A`–`Z` | `0x41` = `A` |
| `0x61`–`0x7a` | `a`–`z` | `0x61` = `a` |

Common symbols in flags are `0x7b` = `{`, `0x7d` = `}`, `0x5f` = `_`, and `0x20` = space. A run of bytes that all sit between `0x20` and `0x7e` is probably text. `man ascii` prints the whole table offline.

```mermaid
flowchart LR
    A["31 movb lines<br/>0x61 0x63 0x61 ..."] --> B["chr() on each value<br/>a c a ..."]
    B --> C["flag<br/>academy{ASCII_IS_EASY_FD7C0181}"]
```

## PIE: Same Code, Shifted Address

A PIE program is loaded at a base address chosen at run time. Here every runtime address was the static address plus `0x555555556000`.

```text
static   0x1209  <+160>
runtime  0x555555557209  <+160>
```

The `<+160>` offset never changes, so it is the safe way to point at a line. Breaking by name with `break main` avoids the problem completely.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| 1 | The 31 `movb` lines each write one byte, each byte is the ASCII code of one character, and together they spell the flag. | Yes |
| 2 | Run `python3 -c "print(chr(0x61))"` on the first value, then do the same for the rest. | Yes |
| — | The file is PIE, so break by name and disassemble again after it stops. | No, tool behaviour |
| — | Runtime addresses are the static ones plus `0x555555556000`, and the `lea`/`call`/`je` lines are printing and stack-check code. | No, reading tool output |

## Dead Ends

- **Comparing the static and runtime addresses of the `lea`, `call` and `je` lines.** This explained PIE, but those lines are the printing and stack-protection code, not the flag.

## Flag

```text
academy{ASCII_IS_EASY_FD7C0181}
```

## Lessons Learned

- Read the challenge text and match its words to the code: "hex ASCII values" pointed straight at the `movb` lines.
- A long run of bytes between `0x20` and `0x7e` is probably text.
- Learn three anchors: `0x30` = `0`, `0x41` = `A`, `0x61` = `a`.
- This flag was built at run time, so `strings` would not find it. Malware hides "stack strings" the same way.
