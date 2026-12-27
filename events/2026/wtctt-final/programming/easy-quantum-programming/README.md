# Easy Quantum Programming

> **Written after the competition, with Claude (AI).** This challenge was not solved during the final.

## Metadata

- Event: Women Thailand Cyber Top Talent 2026, final
- Category: Programming
- Status: Solved after the event
- Files: [`solve.py`](solve.py), [`circuit.svg`](circuit.svg)

## Problem Summary

The page shows five wires and a list of quantum gates. The task is to build a circuit that adds 1 to any number from 0 to 15, where 15 wraps around to 0.

The number is written as `q3 q2 q1 q0`, with `q0` worth 1. The last wire, `q4`, is a helper that starts at 0 and must end at 0.

## TL;DR

This is a binary counter, so flip each bit only when every bit below it is 1, and start with the highest bit. That bit depends on three others, but the biggest gate can only check two, so the helper wire has to remember part of the answer.

## Words You Need

- **Qubit:** the quantum version of a bit. It can be a mixture of 0 and 1, but in this puzzle each one is simply 0 or 1.
- **X:** a gate that flips a bit.
- **CX:** flips a bit if one other bit, called the control, is 1.
- **CCX:** flips a bit if two controls are both 1.
- **Carry:** the 1 that moves to the next column when you add.

The page also offers H, Y, and Z gates, which are important for real quantum effects but not needed for this puzzle.

## Steps

### 1. Find the rule for each bit

Adding 1 always flips `q0`, but every other bit flips only when all the bits below it are 1, because that is when the carry reaches it. For example, the number 7 is `0111` in binary, so adding 1 flips all four bits and gives `1000`, which is 8.

### 2. Start with the highest bit

Each rule needs the old values of the lower bits. If you flip `q0` first, the rule for `q1` reads the new value and gives the wrong answer. The safe order is `q3`, `q2`, `q1`, and finally `q0`.

### 3. Use the helper for q3

The rule for `q3` depends on three bits, but CCX has only two controls. The solution is to divide the work between three gates:

- Gate 1 flips the helper if `q0` and `q1` are both 1, so the helper now remembers that result.
- Gate 2 flips `q3` if `q2` and the helper are both 1, which means that all three lower bits are 1.
- Gate 3 repeats gate 1, which returns the helper to 0 as the puzzle requires.

### 4. Put the gates in order

![Circuit with six gates on five wires. A dot is a bit the gate checks. A circle with a plus is the bit it flips.](circuit.svg)

| Gate | Type | Flips | Only if these are 1 |
| --- | --- | --- | --- |
| 1 | CCX | `q4` | `q0`, `q1` |
| 2 | CCX | `q3` | `q2`, `q4` |
| 3 | CCX | `q4` | `q0`, `q1` |
| 4 | CCX | `q2` | `q0`, `q1` |
| 5 | CX | `q1` | `q0` |
| 6 | X | `q0` | always flips |

### 5. Check all 16 numbers

The inputs are plain 0s and 1s, and these gates only flip bits, so a short Python script can check the whole circuit without a quantum computer:

```text
$ python3 solve.py
 0 ->  1
 1 ->  2
...
14 -> 15
15 ->  0
All 16 inputs are correct, and the helper ends at 0.
```

## A Common Mistake

A single X gate on `q0` gets 8 of the 16 numbers right. It works for every even number, because adding 1 changes only the last bit, but odd numbers also need the carry.

## Flag

Not captured. The circuit was checked with `solve.py`, but it was not submitted to the competition page.

## Takeaway

With these gates and plain inputs, a quantum circuit is ordinary logic that can also run backwards. Two ideas are worth remembering: change the highest bit first, and always clean the helper before you finish.
