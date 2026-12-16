"""Bit-O-Asm-4: replay the if/else in main and print eax.

Source lines (Intel syntax):
    <+15>:  mov    DWORD PTR [rbp-0x4],0x9fe1a
    <+22>:  cmp    DWORD PTR [rbp-0x4],0x2710
    <+29>:  jle    0x55555555514e <main+37>
    <+31>:  sub    DWORD PTR [rbp-0x4],0x65    (else path)
    <+37>:  add    DWORD PTR [rbp-0x4],0x65    (if path: jle jumps here)
"""

eax = 0x9FE1A  # +15

if eax <= 0x2710:  # +22 cmp, +29 jle
    eax += 0x65  # +37
else:
    eax -= 0x65  # +31, then +35 jmp skips +37

print(eax)
