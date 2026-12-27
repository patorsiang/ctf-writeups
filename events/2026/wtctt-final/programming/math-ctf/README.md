# Math CTF

> **Practice version.** The code is new: Claude (AI) wrote it after the competition. It is not the code used in the final.

## Metadata

- Event: Women Thailand Cyber Top Talent 2026, final
- Category: Programming
- Status: Practice version, written after the event
- Files: [`solve.py`](solve.py), [`server.py`](server.py) (practice server)

## Problem Summary

A server asks 50 questions in 120 seconds, and one wrong answer ends the run. 49 of them are maths questions, such as `((296 ^ 4) - 7675782039)`, and the other one is a normal question for a person.

`^` means power, angles are in degrees, and every maths answer is a whole number.

## TL;DR

Write a script that reads each question, calculates the answer with whole numbers, and sends it back. Never run the server's text as code, and let the script ask you when a question is not maths.

## Words You Need

- **Socket:** a connection between two programs, where each side can send and receive text.
- **Float:** the number type that Python uses for decimals. It keeps only about 16 digits, so very long numbers lose accuracy.
- **`eval`:** a Python function that runs any text as code, which is dangerous when the text comes from someone else.

## Steps

```mermaid
flowchart LR
    read["Read until the text ends with ="] --> maths{"Is it maths?"}
    maths -- yes --> work["Work it out with whole numbers"]
    maths -- no --> person["Ask the person at the keyboard"]
    work --> send["Send the answer"]
    person --> send
    send --> read
```

### 1. Wait for the whole question

A question ends with `=` instead of a new line, and the text can arrive in several pieces. The script keeps everything it has received and waits until the last line looks like `Q7: ... =`.

### 2. Read the maths without `eval`

First, change `^` to `**`, because `^` does not mean power in Python. Then `ast.parse` turns the text into a tree without running it. The script walks through the tree and accepts only whole numbers, five operators, and four functions, and it refuses everything else.

### 3. Use whole numbers

In Python, dividing with `/` gives `15820320.0`, but the server does not accept a decimal point. Use `//` instead, which gives `15820320`, and use `math.isqrt` to calculate square roots.

### 4. Round the angle functions

On a computer, `cos(270)` is not exactly 0 but a tiny number very close to it. Every answer is a whole number, so `round` removes the small error.

### 5. Let a person answer the odd one out

One question is not maths, so the script stops and waits for you to type an answer. Stay near the keyboard, because the clock is still running.

## Try It

Start the practice server in one terminal, then the script in another:

```text
python3 server.py
python3 solve.py 127.0.0.1 13370
```

The practice server asks the same kinds of questions, with the same time limit.

## Flag

Not shown, because this code never ran on the competition server. It was tested in two other ways: it beats the practice server, and it gives the right answer to all 49 maths questions saved from the real one.

## Takeaway

Treat text from a server as data, never as code. Decide exactly what you will accept, and refuse everything else.
