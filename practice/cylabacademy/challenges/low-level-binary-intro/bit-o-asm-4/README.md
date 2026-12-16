# Bit-O-Asm-4

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-16 14:49 (the file was downloaded at 11:33, but the timer starts when the drill began)
- Completed: 2026-12-16 15:06 (17 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: [`download/disassembler-dump0_d.txt`](download/disassembler-dump0_d.txt), [`solve.py`](solve.py)
- Skills Learned: if/else in assembly, `cmp` and conditional jumps, `sub` on memory

## Problem Summary

Read an x86-64 assembly dump and report the final value of the `eax` register in decimal, in `academy{n}` format. This time the code has a branch, so only one of its two paths runs.

Source: [CyLab Academy: Bit-O-Asm-4](https://learn.cylabacademy.org/learning-paths/2/23).

## First Observations

- The file is plain text in Intel syntax, so the whole solve happens by reading, the same as in Bit-O-Asm-3.
- The first five lines are the usual function start.
- There is only one local variable, `[rbp-0x4]`, but a `cmp` and two jumps decide what happens to it.

```text
<+15>:    mov    DWORD PTR [rbp-0x4],0x9fe1a
<+22>:    cmp    DWORD PTR [rbp-0x4],0x2710
<+29>:    jle    0x55555555514e <main+37>
<+31>:    sub    DWORD PTR [rbp-0x4],0x65
<+35>:    jmp    0x555555555152 <main+41>
<+37>:    add    DWORD PTR [rbp-0x4],0x65
<+41>:    mov    eax,DWORD PTR [rbp-0x4]
```

## Solve Log

1. Open the dump and skip the function start (`+0` to `+11`).
2. See that `cmp` followed by `jle` is an if/else, and write it as a Python `if` in `solve.py`.
3. My first attempt mixed up the jump target with a value: `(0x9fe1a <= 0x2710 ? 0x55555555514e : 0x9fe1a) - 0x65`. The number after `jle` is the **address of a line of code** (`<main+37>`), not a value.
4. The fix is to treat each branch as a path through the code. The "true" path runs `+37` (`add 0x65`), and the "false" path runs `+31` (`sub 0x65`) and then a `jmp` that skips over `+37`.
5. Compare in decimal: `0x9fe1a` is 654874 and `0x2710` is 10000, so 654874 ≤ 10000 is **false**, `jle` does not jump, and the `sub` runs.
6. Run `solve.py`, which prints 654874 − 101 = 654773.

## Trace Table

The condition is false, so line `+37` never runs and is struck out below.

| Line | Instruction | `[rbp-0x4]` | `eax` | Note |
| --- | --- | --- | --- | --- |
| `+15` | `mov [rbp-0x4],0x9fe1a` | 654874 | — | |
| `+22` | `cmp [rbp-0x4],0x2710` | 654874 | — | compares 654874 with 10000 and changes only the flags |
| `+29` | `jle <main+37>` | 654874 | — | 654874 is not ≤ 10000, so there is no jump |
| `+31` | `sub [rbp-0x4],0x65` | 654773 | — | 654874 − 101 |
| `+35` | `jmp <main+41>` | 654773 | — | always jumps, so it skips `+37` |
| ~~`+37`~~ | ~~`add [rbp-0x4],0x65`~~ | — | — | skipped |
| `+41` | `mov eax,[rbp-0x4]` | 654773 | **654773** | the return value |

```mermaid
flowchart TD
    A["+15: x = 0x9fe1a (654874)"] --> B{"+22 cmp x, 0x2710<br/>+29 jle: is x ≤ 10000?"}
    B -- "yes (jump to +37)" --> C["+37: x = x + 0x65"]
    B -- "no (fall through)" --> D["+31: x = x − 0x65"]
    D --> E["+35: jmp to +41"]
    C --> F["+41: eax = x, then ret"]
    E --> F
    F --> G["654773<br/>academy{654773}"]
```

## The C Code It Probably Came From

```c
int main(int argc, char *argv[]) {
    int x = 654874;          // +15
    if (x <= 10000) {        // +22 cmp, +29 jle jumps to the "true" code
        x += 101;            // +37
    } else {
        x -= 101;            // +31, then the +35 jmp skips the "true" code
    }
    return x;                // +41, then ret
}
```

The compiler put the `else` code straight after the jump and the `if` code further down. That is why `jle` jumps forward to the `add`, while the `sub` comes first in the listing.

## How `cmp` and Conditional Jumps Work

`cmp a, b` works out `a − b` and throws the answer away. It keeps only the **flags**, which are small yes/no bits such as "the answer was zero" (ZF) or "the answer was negative" (SF). The jump right after it reads those flags to decide whether to jump.

So always read the two lines as a pair: `cmp a, b` followed by `jXX` means "jump if `a` XX `b`".

| Instruction | Name | Jumps when (after `cmp a, b`) | C meaning |
| --- | --- | --- | --- |
| `jmp` | jump | always | the end of an `if` block, or `goto` |
| `je` / `jz` | jump if equal / zero | `a == b` | `==` |
| `jne` / `jnz` | jump if not equal / not zero | `a != b` | `!=` |
| `jl` | jump if less | `a < b` (signed) | `<` |
| `jle` | jump if less or equal | `a <= b` (signed) | `<=` |
| `jg` | jump if greater | `a > b` (signed) | `>` |
| `jge` | jump if greater or equal | `a >= b` (signed) | `>=` |
| `jb` | jump if below | `a < b` (unsigned) | `<` on unsigned numbers |
| `ja` | jump if above | `a > b` (unsigned) | `>` on unsigned numbers |

Three more things are worth knowing:

- **`test a, b`** works out `a AND b` and keeps only the flags. The pair `test eax, eax` and `je` means "jump if `eax` is 0", which is the usual way to write `if (x == 0)` or `if (!ptr)`.
- **Less and greater are for signed numbers, below and above are for unsigned ones.** The idea is the same, but the CPU reads different flags.
- **The compiler often flips the test.** The C code may say `if (x > 10000) { … }`, while the assembly uses `jle` to *skip* that block, so read what the jump does rather than guessing what the C said.

### Reading Tip

The number after a jump is **where the code goes next**, never a value to compute with. gdb and objdump print a label next to it (`<main+37>`), so find that line in the listing and follow the path from there.

## Every Line Explained

| Line | Instruction | What it does |
| --- | --- | --- |
| `+0` to `+11` | function start | The same five lines as in every step so far, and none of the values we track change. |
| `+15` | `mov [rbp-0x4],0x9fe1a` | Local variable x = 654874. |
| `+22` | `cmp [rbp-0x4],0x2710` | Compares x with 10000 and sets the flags. |
| `+29` | `jle 0x...514e <main+37>` | If x ≤ 10000, it jumps to `+37`, and otherwise it carries on to `+31`. |
| `+31` | `sub [rbp-0x4],0x65` | x = x − 101, which is the "else" path. |
| `+35` | `jmp 0x...5152 <main+41>` | Always jumps to `+41`, so the "if" code at `+37` is skipped. |
| `+37` | `add [rbp-0x4],0x65` | x = x + 101, which is the "if" path, and it does not run here. |
| `+41` | `mov eax,[rbp-0x4]` | Loads x into `eax` as the return value. |
| `+44` | `pop rbp` | Puts the caller's `rbp` back. |
| `+45` | `ret` | Returns to the caller with the result in `eax`. |

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| — | The number after `jle` is the address of a line of code, not a value, and each branch is a path through the code. | No, it explains how to read `jle`, not the answer |
| — | `0x9fe1a` is 654874 (already known from Bit-O-Asm-3), and `0x2710` is for me to convert. | No, number conversion |

## Flag

```text
academy{654773}
```

## Lessons Learned

- `cmp` followed by a conditional jump is an if/else, so I read the two lines as one pair.
- The number after a jump is a place in the code, not a number to compute with.
- Follow only the path that really runs, and cross out the lines that get skipped.
- An unconditional `jmp` at the end of one branch is how the compiler jumps over the other branch.
