# The Numbers

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: Cryptography
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-16 16:43
- Completed: 2026-12-16 16:59 (16 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: [`download/the_numbers.png`](download/the_numbers.png), [`solve.py`](solve.py)
- Skills Learned: spotting a substitution cipher, A1Z26, turning numbers into letters with `chr()`

## Problem Summary

The challenge gives one picture, `the_numbers.png`, which shows a line of numbers with a `{` and a `}` in it. The numbers stand for the flag.

Source: [CyLab Academy: The Numbers](https://learn.cylabacademy.org/library/68) (picoCTF 2019).

## First Observations

![the_numbers.png](download/the_numbers.png)

```text
16 9 3 15 3 20 6 { 20 8 5 14 21 13 2 5 18 19 13 1 19 15 14 }
```

- Every number is between 1 and 26, the same as the number of letters in the alphabet.
- The `{` and `}` are kept as they are, so the shape matches a flag like `prefix{...}`.
- The first group has 7 numbers, which is the length of `picoctf`, and 16 is `p` because `p` is the 16th letter.

## Solve Log

1. Look at the image and see that every number is between 1 and 26, so each number is likely a letter: 1 = a, 2 = b, and so on. This cipher is called **A1Z26**.
2. Type the numbers into `solve.py` as one string, with spaces between them.
3. Split the string on spaces, and keep `{` and `}` as they are.
4. Turn each number into a letter with `chr(n + 96)`, because `a` is 97 in ASCII.
5. Run it and get `picoctf{thenumbersmason}`.

```sh
python3 solve.py
# picoctf{thenumbersmason}
```

## Why `+ 96`

`chr()` turns an ASCII number into its character, and the letters start partway through the ASCII table:

| Number in the image | `+ 96` | `chr()` | `+ 64` | `chr()` |
| --- | --- | --- | --- | --- |
| 1 | 97 | `a` | 65 | `A` |
| 2 | 98 | `b` | 66 | `B` |
| 16 | 112 | `p` | 80 | `P` |
| 26 | 122 | `z` | 90 | `Z` |

So `+ 96` gives lowercase letters and `+ 64` gives capital letters, and `solve.py` keeps both choices in a comment.

```mermaid
flowchart LR
    A["16 9 3 15 3 20 6"] --> B["+ 96"]
    B --> C["112 105 99 111 99 116 102"]
    C --> D["chr()"]
    D --> E["picoctf"]
```

## How to Recognise Simple Ciphers

The first question in an easy crypto challenge is "which characters can appear?" The answer usually names the cipher.

| Cipher | Clue | Decode with |
| --- | --- | --- |
| A1Z26 | numbers from 1 to 26 | `chr(n + 96)` |
| ASCII codes | numbers from 32 to 126 | `chr(n)` |
| Caesar or ROT13 | only letters, and the flag prefix is shifted (`cvpbPGS{`) | CyberChef ROT13, or try all 25 shifts |
| Base64 | `A–Z a–z 0–9 + /`, often ending in `=` | `base64 -d` |
| Hex | only `0–9` and `a–f`, with an even length | `xxd -r -p` |

A1Z26 is not real encryption, because there is no key, so anyone who spots the pattern can read the message. It is a **substitution cipher**, which means each letter is swapped for another symbol.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| — | How to turn numbers into letters: `chr(n + 64)` or `chr(n + 96)`, `string.ascii_uppercase`, or CyberChef "A1Z26 Cipher Decode". | No, tool help, because I had already worked out that 1 = a |

## Flag

```text
picoctf{thenumbersmason}
```

## Lessons Learned

- Look at the range of the values first, because numbers from 1 to 26 point straight at A1Z26.
- Check the flag prefix against the first few numbers to confirm the cipher in seconds.
- Keep the symbols that aren't part of the cipher, such as `{` and `}`, exactly where they are.
- `chr(n + 96)` gives lowercase letters and `chr(n + 64)` gives capital letters.
