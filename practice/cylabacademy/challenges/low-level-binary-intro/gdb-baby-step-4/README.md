# GDB Baby Step 4

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 1); accepted on CyLab
- Started: 2026-12-15 17:44 (paused 17:57 after 13 min)
- Completed: 2026-12-16 09:28 (resumed 09:05, 36 min in total, 6 min over the 30 min box)
- Re-solve: not required (hint level below 2)
- Files: [`download/debugger0_d`](download/debugger0_d)
- Skills Learned: following a `call` into another function, `disassemble <name>`, the `imul` instruction

## Problem Summary

`main` calls a helper function that multiplies a number by a constant. Find that constant, convert it to decimal, and submit it in `academy{...}` format.

Source: [CyLab Academy: GDB Baby Step 4](https://learn.cylabacademy.org/learning-paths/2/33).

## First Observations

- `main` is longer than in the earlier steps, and it has a `call` line that the earlier steps did not have.
- gdb prints the name of the called function next to its address, because this program still has its function names.

```text
0x0000000000401140 <+36>:    mov    edi,eax
0x0000000000401142 <+38>:    call   0x401106 <func1>
0x0000000000401147 <+43>:    mov    DWORD PTR [rbp-0x8],eax
0x000000000040114a <+46>:    mov    eax,DWORD PTR [rbp-0x4]
```

## Solve Log

1. Open the file in gdb and show `main` in Intel syntax:

   ```text
   gdb-multiarch debugger0_d
   (gdb) set disassembly-flavor intel
   (gdb) disassemble main
   ```

2. Look inside the function that `main` calls, by its name:

   ```text
   (gdb) disassemble func1
   0x0000000000401111 <+11>:    mov    -0x4(%rbp),%eax
   0x0000000000401114 <+14>:    imul   $0x3269,%eax,%eax
   0x000000000040111a <+20>:    pop    %rbp
   ```

3. The `imul` line multiplies `eax` by the constant `0x3269`. Convert it to decimal in gdb:

   ```text
   (gdb) p 0x3269
   $1 = 12905
   ```

4. Wrap the number in the flag format: `academy{12905}`.

This step did not need the program to run at all, because the constant is written in the code.

## What Each Command Means

| Piece | Meaning |
| --- | --- |
| `disassemble func1` | Shows the code of any function by its name, not only `main`. |
| `info functions` | Lists every function name in the program, which is a good first command on a new file. |
| `set disassembly-flavor intel` | Switches to Intel syntax, and it must be typed again in every new gdb session. |
| `p 0x3269` | Prints a hex number in decimal. |
| `call 0x401106 <func1>` | Jumps to another function and comes back when it returns. |
| `imul $0x3269,%eax,%eax` | **I**nteger **MUL**tiply, so `eax = eax × 0x3269` (this is AT&T syntax). |

`func1` came out in AT&T syntax because I had started a new gdb session without `set disassembly-flavor intel`. In AT&T syntax, registers start with `%`, numbers start with `$`, and the result goes on the right.

## Key Idea: Follow the Call

The answer was not in `main` at all. `main` passes its number to `func1` in the `edi` register, and `func1` does the work.

```mermaid
flowchart LR
    A["main<br/>edi = 0x28e (654)"] -->|call| B["func1<br/>eax = edi × 0x3269"]
    B -->|ret, result in eax| C["main<br/>stores the result, then returns 654"]
    B -.-> D["flag<br/>0x3269 = 12905"]
```

`main` saves the result of `func1` into `[rbp-0x8]` and then loads `0x28e` into `eax` again, so `main` still returns 654. That is why reading `eax` at the end of `main` gave the wrong answer.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| 1 | `main` has a `call` line to `func1` that I had not looked inside, and the challenge is about what happens in that function. | Yes |
| — | `4198684` is `0x40111c`, the address of `main` itself, left over in `eax` before `main` set it. | No, reading tool output |
| — | `0x40113d` is an address, not a value, so it is never the answer. | No, same as Step 2 |
| — | The `%` signs mean AT&T syntax, because Intel syntax was not set in this session. | No, tool state |
| — | Claude did not convert `0x3269` for me, and pointed me at `p 0x3269`. | No, tool syntax |

## Dead Ends

- **Copying `debugger0_b` instead of `debugger0_d`.** The copy failed and qemu could not start. I fixed the file name myself.
- **Reading `eax` at `leave` (`0x40114d`).** It held 654, the number `main` returns. Submitting `academy{654}` was rejected because the challenge asks for the constant in `func1`.
- **Reading `eax` at `+33` (`0x40113d`).** It held `4198684` (`0x40111c`), the address of `main`, because `main` had not set `eax` yet. Submitting `academy{4198684}` was rejected.

Both wrong tries moved the breakpoint without changing the question I was asking. Re-reading the challenge text first would have saved them.

## Flag

```text
academy{12905}
```

## Lessons Learned

- Read the challenge question first, and pick the tool after that.
- `call <name>` means the answer may be inside another function, and `disassemble <name>` shows it.
- When a constant is written in the code, reading the code statically is faster than running the program.
- `imul` is integer multiply. I can break any x86 instruction name into its parts and look it up.
