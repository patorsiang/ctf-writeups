"""The Numbers: decode the A1Z26 cipher in the_numbers.png (1 = a, 2 = b, ...)."""

challenge = "16 9 3 15 3 20 6 { 20 8 5 14 21 13 2 5 18 19 13 1 19 15 14 }"

for ch in challenge.split(" "):
    if ch in ("{", "}"):
        print(ch, end="")
    else:
        # + 64 uppercase (A = 65), + 96 lowercase (a = 97)
        print(chr(int(ch) + 96), end="")
print()  # picoctf{thenumbersmason}
