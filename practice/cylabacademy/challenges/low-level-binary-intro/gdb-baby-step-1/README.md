# GDB Baby Step 1

## Metadata

- Platform: CyLab Academy
- Learning Path: Low Level Binary Intro
- Category: Reverse Engineering / x86-64
- Difficulty: Easy
- Status: Solved (F-track, no AI, hint level 2)
- Started: 2026-12-14
- Completed: 2026-12-14
- Re-solve: due 2026-12-21
- Files: [`download/debugger0_a`](download/debugger0_a)
- Skills Learned: loading an x86-64 binary in `gdb-multiarch`, Intel syntax, reading a return value from `eax`

## Problem Summary

Open the program `debugger0_a` in a debugger and find the value held in the `eax` register at the end of `main`, then submit that value as a decimal number in `academy{n}` format.

Source: [CyLab Academy: GDB Baby Step 1](https://learn.cylabacademy.org/learning-paths/2/25).

## First Observations

- The file is a 64-bit Linux program built for x86-64 processors, and it still contains its function names, so `main` is easy to find.
- My Mac and the `ctf-pwn-box` container both run on ARM processors, so plain `gdb` decodes the machine code as ARM instructions and prints garbage.
- You only need to read the code, not run it.

## Solve Log

1. Start the pwn-box in the challenge folder:

   ```sh
   docker run --rm -it -v "$PWD":/work ctf-pwn-box
   ```

2. Open the file in the debugger that understands x86-64:

   ```sh
   gdb-multiarch debugger0_a
   ```

3. Switch to Intel syntax, then show the code of `main`:

   ```text
   (gdb) set disassembly-flavor intel
   (gdb) disassemble main
   ```

   Output:

   ```text
   Dump of assembler code for function main:
      0x0000000000001129 <+0>:     endbr64
      0x000000000000112d <+4>:     push   rbp
      0x000000000000112e <+5>:     mov    rbp,rsp
      0x0000000000001131 <+8>:     mov    DWORD PTR [rbp-0x4],edi
      0x0000000000001134 <+11>:    mov    QWORD PTR [rbp-0x10],rsi
      0x0000000000001138 <+15>:    mov    eax,0x86342
      0x000000000000113d <+20>:    pop    rbp
      0x000000000000113e <+21>:    ret
   End of assembler dump.
   ```

4. Convert the hex value to decimal:

   ```sh
   python3 -c "print(0x86342)"
   ```

   Output: `549698`

## Key Idea

On x86-64, a function hands back its result in the `eax` register, so the last instruction that writes to `eax` before `ret` sets the return value. In this program that instruction is `mov eax,0x86342`, and the instructions after it (`pop rbp` and `ret`) never change `eax`.

```mermaid
flowchart LR
    A["mov eax, 0x86342"] --> B["pop rbp<br/>(eax unchanged)"] --> C["ret<br/>main returns eax"]
    C --> D["0x86342 = 549698"]
```

## Dead Ends

- **Plain `gdb` on an ARM machine.** `disassemble main` printed `.inst ... ; undefined` and then `Cannot access memory`. The file was fine, because the real problem was that the debugger was decoding x86 instructions as ARM instructions. Fix: use `gdb-multiarch`, or type `set architecture i386:x86-64` first.
- **Ctrl-C to leave gdb.** It only prints `Quit`. Type `quit` (or `q`), or press Ctrl-D.

## Flag

```text
academy{549698}
```

## Lessons Learned

- Use `gdb-multiarch` for x86 programs on an ARM machine, since garbage output usually means the debugger picked the wrong processor type, not that the file is broken.
- Run `set disassembly-flavor intel` before disassembling, because Intel syntax is easier to read than the default AT&T syntax.
- The return value lives in `eax` right before `ret`.
- Typing `p 0x86342` inside gdb converts a hexadecimal value to decimal without leaving the debugger.

## Follow-Up

- Re-solve without notes, hints or AI on 2026-12-21. Record the result in [the queue](../../../queue.md).
