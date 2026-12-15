# GDB Baby Step 2

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 1)
- Started: 2026-12-15 12:14
- Completed: 2026-12-15 12:40 (26 min, inside the 30 min box)
- Re-solve: not required (hint level below 2)
- Files: [`download/debugger0_b`](download/debugger0_b)
- Skills Learned: dynamic analysis with qemu and `gdb-multiarch`, breakpoints at an address, reading a register

## Problem Summary

Open the program `debugger0_b`, find the value held in the `eax` register at the end of `main`, and submit that value as a decimal number in `academy{n}` format.

Source: [CyLab Academy: GDB Baby Step 2](https://learn.cylabacademy.org/learning-paths/2/29).

## First Observations

- In Step 1, `eax` received one fixed number, but here `main` contains a loop that keeps changing a value before that value is copied into `eax`.
- Because I barely remembered assembly, I chose to run the program and read `eax` at the end instead of working out the loop by hand.
- The file is not position independent, so its addresses, such as `0x401142`, stay the same on every run.

## Solve Log

1. Show the code of `main`, the same way as in Step 1:

   ```text
   (gdb) set disassembly-flavor intel
   (gdb) disassemble main
   ```

   The last three lines were:

   ```text
   0x000000000040113e <+56>:    mov    eax,DWORD PTR [rbp-0x4]
   0x0000000000401141 <+59>:    pop    rbp
   0x0000000000401142 <+60>:    ret
   ```

2. Start the program under qemu and connect gdb to it. Running the file straight from the shared `/work` folder failed with `Exec format error`, but copying it to `/tmp` first fixed that:

   ```sh
   cp ./debugger0_b /tmp/v && chmod +x /tmp/v
   qemu-x86_64 -L /usr/x86_64-linux-gnu -g 1234 /tmp/v &
   gdb-multiarch -q /tmp/v -ex 'target remote :1234'
   ```

   gdb printed `Remote debugging using :1234` and paused at `0x00002aaaab2cb550 in ?? ()`. That spot belongs to the system loader, which prepares the program before `main` starts.

3. Stop at the `ret` of `main`. By then, `eax` holds its final value:

   ```text
   (gdb) break *0x401142
   Breakpoint 1 at 0x401142
   (gdb) c
   Breakpoint 1, 0x0000000000401142 in main ()
   ```

4. Print `eax` in decimal:

   ```text
   (gdb) p $eax
   $1 = 307019
   ```

## What Each Command and Option Means

| Piece | Meaning |
| --- | --- |
| `cp ./debugger0_b /tmp/v` | Copies the file out of the folder shared with the Mac. qemu refused to load it from there. |
| `chmod +x /tmp/v` | Marks the copy as a program that may run. |
| `qemu-x86_64` | Runs an x86-64 program on the box's ARM chip by translating each instruction. |
| `-L /usr/x86_64-linux-gnu` | Tells qemu where the x86-64 system libraries live. The program needs them to start. |
| `-g 1234` | Pauses the program at its first instruction and waits for a debugger on port 1234. |
| `&` | Runs qemu in the background, so the same terminal can start gdb. |
| `gdb-multiarch` | A gdb that understands x86-64 code. The plain `gdb` in the box only reads ARM. |
| `-q` | Quiet mode. It skips the long copyright text. |
| `-ex 'target remote :1234'` | Runs a gdb command at startup. This one connects to the paused program on port 1234. |
| `break *0x401142` | Stops at the instruction at that exact address. The `*` means "address", not a function name. |
| `c` | Short for `continue`. It runs the program until it hits a breakpoint. |
| `p $eax` | Prints the `eax` register. `p` shows numbers in decimal by default. |

The address `0x401142` came from the disassembly. It is the `ret` line, 60 bytes after the start of `main` (`0x401106 + 60`). So `break *main+60` stops at the same place.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| 1 | `eax` is not one fixed number this time. I could work it out by hand (static) or run it and read `eax` (dynamic). | Yes |
| — | How to set a breakpoint at an address (`break *ADDR`). | No, tool syntax |
| — | What `*0x401142` means. | No, tool syntax |
| — | `0x401142` is where the program stopped, not the answer. Print `eax`. | No, repeated advice |
| — | Fix `Exec format error` by copying the file to `/tmp`, from my own kit notes. | No, setup fix |

## Key Idea

Static analysis means reading the code without running it, while dynamic analysis means running the program and reading its state at the right moment. When the code is hard to follow, stopping at `ret` and reading one register gives you the result without understanding every instruction.

```mermaid
flowchart LR
    A["qemu -g 1234<br/>program paused"] --> B["gdb: target remote :1234"]
    B --> C["break *0x401142<br/>(the ret)"]
    C --> D["c<br/>run the loop"]
    D --> E["p $eax<br/>307019"]
```

## Static Check (After Solving)

Reading the assembly gives the same number. The code uses three local variables: a total, a limit and a counter.

```text
[rbp-0x4] = 0x1e0da   total   = 123098
[rbp-0xc] = 0x25f     limit   = 607
[rbp-0x8] = 0x0       counter = 0
loop while counter < limit (cmp + jl):
    total   += counter
    counter += 1
eax = total
```

The loop adds every number from 0 to 606, and that sum is `606 × 607 / 2 = 183921`, so the final total is `123098 + 183921 = 307019`.

## Dead Ends

- **Running qemu on the file in `/work/download`.** It printed `Exec format error`, even though `file` showed a valid x86-64 program with the expected BuildID. Copying it to `/tmp` and running `chmod +x` fixed the problem, although the exact cause is still unknown.
- **Converting the address to decimal.** `0x401142` is where the program stopped. It is never the answer.

## Flag

```text
academy{307019}
```

## Lessons Learned

- When assembly is hard to read, stop at `ret` and print `eax`.
- Keep the address and the value apart, because the address tells you where the program is, while the register tells you what it computed.
- Use the `/tmp` copy with `chmod +x` to start a program under qemu in the pwn-box.
- `cmp` followed by `jl` ("jump if less") is how a `for` loop looks in assembly.
