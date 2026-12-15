# GDB Baby Step 3

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 3); portal acceptance not confirmed
- Started: 2026-12-15 14:26
- Completed: 2026-12-15 15:15 (49 min, 19 min over the 30 min box)
- Re-solve: due 2026-12-22
- Files: [`download/debugger0_c`](download/debugger0_c)
- Skills Learned: reading memory with `x/4xb`, little-endian byte order, choosing where to break

## Problem Summary

Find the four bytes of memory where `main` stores the constant `0x2262c96b`, and submit them in the order they sit in memory, in `academy{0x...}` format.

Source: [CyLab Academy: GDB Baby Step 3](https://learn.cylabacademy.org/learning-paths/2/31).

## First Observations

- This step asks about memory, not about the value in `eax`, so `p $eax` is not enough this time.
- The line at `+15` stores the constant into a local variable at `[rbp-0x4]`.
- The line at `+25` is `pop rbp`, which changes `rbp` just before `main` returns.

```text
0x0000000000401115 <+15>:    mov    DWORD PTR [rbp-0x4],0x2262c96b
0x000000000040111c <+22>:    mov    eax,DWORD PTR [rbp-0x4]
0x000000000040111f <+25>:    pop    rbp
0x0000000000401120 <+26>:    ret
```

## Solve Log

1. Start the program under qemu and connect gdb, the same way as in Step 2:

   ```sh
   cp ./debugger0_c /tmp/v && chmod +x /tmp/v
   qemu-x86_64 -L /usr/x86_64-linux-gnu -g 1234 /tmp/v &
   gdb-multiarch -q /tmp/v -ex 'target remote :1234'
   ```

2. Break at `+22`, which runs after the store at `+15` and before `pop rbp` at `+25`, then continue:

   ```text
   (gdb) break *0x40111c
   Breakpoint 1 at 0x40111c
   (gdb) c
   Breakpoint 1, 0x000000000040111c in main ()
   ```

3. Read the four bytes at the local variable:

   ```text
   (gdb) x/4xb $rbp-4
   0x2aaaab2abc1c: 0x6b    0xc9    0x62    0x22
   ```

4. Join the bytes in memory order and wrap them in the flag format: `academy{0x6bc96222}`.

## What Each Command Means

| Piece | Meaning |
| --- | --- |
| `break *0x40111c` | Pauses the program just before the instruction at that address runs. |
| `c` | Runs the program until it reaches a breakpoint. |
| `x/4xb $rbp-4` | Shows memory: `4` items, in he`x`, each one `b`yte, starting at the address `rbp - 4`. |
| `$rbp` | The value of the `rbp` register, which points at the current function's local variables. |
| `help x` | Shows gdb's own guide to the `x` command and its format letters. |

The numbers that `x` prints are the bytes stored at that address. They are values, not new addresses, so feeding them back into `x` gives `Cannot access memory`.

## Key Idea: Little-Endian

x86 stores a number in memory with its lowest byte first. The code shows the constant as `0x2262c96b`, but memory holds the same four bytes in reverse order.

```text
constant in the code:   22 62 c9 6b
bytes in memory:        6b c9 62 22
```

```mermaid
flowchart LR
    A["mov [rbp-0x4], 0x2262c96b"] --> B["memory at rbp-4<br/>6b c9 62 22"]
    B --> C["flag<br/>academy{0x6bc96222}"]
```

## How to Choose Where to Break

A breakpoint pauses the program just before its line runs, so the right spot is after the line that writes the value and before the line that destroys it.

| Step | Want | Written at | Destroyed at | Valid breaks |
| --- | --- | --- | --- | --- |
| 1 | `eax` | `+15` | never | `+20` or `+21` |
| 2 | `eax` | `+56` | never | `+59` or `+60` |
| 3 | `[rbp-0x4]` | `+15` | `+25` (`pop rbp`) | `+22` or `+25` |

When I am unsure, I can break at the start of `main`, run `display/4xb $rbp-4`, and step with `ni`, which shows the bytes after every instruction.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| 1 | This step is about how a value is stored in memory, not a register, and `help x` shows the command for reading memory. | Yes |
| 2 | The address is inside the `[...]` of the line that stores the constant, gdb accepts it as `$rbp-4`, and the memory only holds the value after that line runs. | Yes |
| 3 | `pop rbp` changes `rbp`, so breaking at `ret` reads the wrong memory, and the breakpoint must come before `pop rbp`. | Yes |
| — | `No registers` means no program is running yet. | No, tool state |
| — | The program exited because `0x401142` came from Step 2, not this file. | No, pointed back to my own output |
| — | `ADDRESS` was a placeholder, and each listing line starts with its address. | No, tool syntax |
| — | `$rbp` was 0 at the loader, so `$rbp-4` wrapped to `0xfffffffffffffffc`. | No, tool state |
| — | The bytes that `x` prints are values, not addresses. | No, tool syntax |

## Dead Ends

- **Guessing addresses like `0x11` and `0x22`.** Memory that low is not used by the program, so gdb could not read it.
- **Reusing `0x401142` from Step 2.** That address is past the end of this `main`, so the breakpoint never triggered and the program exited with code `0153`.
- **Typing `break *ADDRESS` literally.** The word was a placeholder for a real address from the listing.
- **Reading `$rbp-4` while paused at the loader.** `rbp` was still 0 there, so the address wrapped around to `0xfffffffffffffffc`.
- **Breaking at `ret` (`0x401120`).** By then `pop rbp` had changed `rbp`, so `x/4xb $rbp-4` showed unrelated bytes (`d7 3f 56 ba`). Submitting those as `academy{0xd73f56ba}` was rejected.

## Flag

```text
academy{0x6bc96222}
```

## Lessons Learned

- x86 is little-endian, so the bytes in memory are the constant's bytes in reverse order.
- Local variables addressed through `rbp` must be read before `pop rbp` or `leave` runs.
- Pick a breakpoint by asking which line writes the value and which line destroys it.
- Compare what memory shows with what the code wrote before submitting, because a mismatch means I am reading the wrong place.
