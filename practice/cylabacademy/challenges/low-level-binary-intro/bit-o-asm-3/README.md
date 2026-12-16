# Bit-O-Asm-3

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 1); accepted on CyLab
- Started: 2026-12-16 11:07
- Completed: 2026-12-16 11:22 (15 min, inside the 30 min box)
- Re-solve: not required (hint level below 2)
- Files: [`download/disassembler-dump0_c.txt`](download/disassembler-dump0_c.txt)
- Skills Learned: trace tables, reading a function with no program to run, `imul` and `add`

## Problem Summary

Read an x86-64 assembly dump and report the final value of the `eax` register in decimal, in `academy{n}` format, using only a text file because there is no program to run.

Source: [CyLab Academy: Bit-O-Asm-3](https://learn.cylabacademy.org/learning-paths/2/21).

## First Observations

- The file is plain text in Intel syntax, so neither gdb nor qemu is needed, and the whole solve happens by reading.
- The first five lines are the usual function start, the same as in every GDB Baby step.
- The real work is in `+15` to `+44`, and it uses only `mov`, `imul` and `add`.

```text
<+15>:    mov    DWORD PTR [rbp-0xc],0x9fe1a
<+22>:    mov    DWORD PTR [rbp-0x8],0x4
<+29>:    mov    eax,DWORD PTR [rbp-0xc]
<+32>:    imul   eax,DWORD PTR [rbp-0x8]
<+36>:    add    eax,0x1f5
<+41>:    mov    DWORD PTR [rbp-0x4],eax
<+44>:    mov    eax,DWORD PTR [rbp-0x4]
```

## Solve Log

1. Open the dump in VS Code, which shows it without the binary warning because it is plain text.
2. Skip the function start (`+0` to `+11`), which only sets up the stack frame and saves the arguments.
3. Track the values line by line in a trace table, starting at `+15` and going down to `ret`, changing only what each line writes.
4. Convert the hex numbers to decimal: `0x9fe1a` = 654874, `0x4` = 4, `0x1f5` = 501.
5. Read `eax` at `ret`: 654874 × 4 + 501 = 2619997.

## Trace Table

`—` means the value is not set yet.

| Line | Instruction | `[rbp-0xc]` | `[rbp-0x8]` | `[rbp-0x4]` | `eax` |
| --- | --- | --- | --- | --- | --- |
| `+15` | `mov [rbp-0xc],0x9fe1a` | 654874 | — | — | — |
| `+22` | `mov [rbp-0x8],0x4` | 654874 | 4 | — | — |
| `+29` | `mov eax,[rbp-0xc]` | 654874 | 4 | — | 654874 |
| `+32` | `imul eax,[rbp-0x8]` | 654874 | 4 | — | 2619496 |
| `+36` | `add eax,0x1f5` | 654874 | 4 | — | 2619997 |
| `+41` | `mov [rbp-0x4],eax` | 654874 | 4 | 2619997 | 2619997 |
| `+44` | `mov eax,[rbp-0x4]` | 654874 | 4 | 2619997 | **2619997** |

```text
eax = 0x9fe1a × 0x4 + 0x1f5
    = 654874  × 4   + 501
    = 2619997
```

## Every Line Explained

| Line | Instruction | What it does |
| --- | --- | --- |
| `+0` | `endbr64` | Marks a safe landing spot for a CPU security feature, and no values change. |
| `+4` | `push rbp` | Saves the caller's `rbp` so it can be put back at the end. |
| `+5` | `mov rbp,rsp` | Points `rbp` at this function's own stack area, so `[rbp-0x..]` means a local variable. |
| `+8` | `mov [rbp-0x14],edi` | Saves the first argument, `argc`. It is not used again. |
| `+11` | `mov [rbp-0x20],rsi` | Saves the second argument, `argv`. It is not used again. |
| `+15` | `mov [rbp-0xc],0x9fe1a` | Local variable A = 654874. |
| `+22` | `mov [rbp-0x8],0x4` | Local variable B = 4. |
| `+29` | `mov eax,[rbp-0xc]` | Copies A into `eax`, and A keeps its value because `mov` copies rather than moves. |
| `+32` | `imul eax,[rbp-0x8]` | `eax = eax × B`, an integer multiply. |
| `+36` | `add eax,0x1f5` | `eax = eax + 501`. |
| `+41` | `mov [rbp-0x4],eax` | Local variable C = `eax`. |
| `+44` | `mov eax,[rbp-0x4]` | Loads C back into `eax` as the return value. |
| `+47` | `pop rbp` | Puts the caller's `rbp` back, while `eax` stays the same. |
| `+48` | `ret` | Returns to the caller with the result in `eax`. |

Lines `+41` and `+44` store a value and load it straight back, because the program was built without optimisation (`-O0`) and the compiler then saves and reloads every C variable.

## How to Read `DWORD PTR [rbp-0xc]`

| Piece | Meaning |
| --- | --- |
| `[ ... ]` | The memory at this address, not the address itself. |
| `rbp-0xc` | The address, 12 bytes below `rbp`. |
| `DWORD PTR` | Use 4 bytes, the size of a C `int`. |

The sizes are `BYTE` = 1, `WORD` = 2, `DWORD` = 4 and `QWORD` = 8 bytes, and `eax` is the lower 4 bytes of the 8-byte `rax` register.

## The C Code It Probably Came From

```c
int main(int argc, char *argv[]) {   // +8, +11
    int a = 654874;                    // +15
    int b = 4;                         // +22
    int c = a * b + 501;               // +29 to +41
    return c;                          // +44, then ret
}
```

```mermaid
flowchart LR
    A["a = 0x9fe1a<br/>654874"] --> C["eax = a × b<br/>2619496"]
    B["b = 0x4<br/>4"] --> C
    C --> D["eax + 0x1f5<br/>2619997"]
    D --> E["ret<br/>academy{2619997}"]
```

## Hex to Decimal

Each hex digit is worth 16 times the digit to its right, and `a`–`f` stand for 10–15.

| Digit | `9` | `f` | `e` | `1` | `a` |
| --- | --- | --- | --- | --- | --- |
| Value | 9 | 15 | 14 | 1 | 10 |
| × place | 65536 | 4096 | 256 | 16 | 1 |
| = | 589824 | 61440 | 3584 | 16 | 10 |

The sum is 654874. In practice, use `python3 -c "print(0x9fe1a * 0x4 + 0x1f5)"`, `echo $((0x9fe1a))` or `p 0x9fe1a` in gdb.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| 1 | Skip the first five lines, make a trace table for `[rbp-0xc]`, `[rbp-0x8]` and `eax`, and the answer is `eax` at the end. | Yes |
| — | With a text file, you act as the CPU and track values in a trace table, shown on a made-up example. | No, the only possible method for a text dump |

## Flag

```text
academy{2619997}
```

## Lessons Learned

- When there is no program to run, a trace table turns the code into a sequence of small sums that I can check one at a time.
- Skip the function start (`push rbp; mov rbp,rsp`) and the function end (`pop rbp` or `leave`, then `ret`), because they only manage the stack frame.
- Each `[rbp-0x..]` is a local variable, so each one gets its own column in the trace table.
- The value in `eax` just before `ret` is what the function returns.
