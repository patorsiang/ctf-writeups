"""Check a circuit that adds 1 to a 4-bit number (15 wraps around to 0).

q0 is worth 1 and q3 is worth 8. q4 is a helper: it starts at 0 and must end at 0.
The inputs are plain 0s and 1s, and these gates only flip bits, so normal Python can check it.
"""

# (bit to flip, bits that must all be 1)
CIRCUIT = [
    (4, [0, 1]),  # CCX: note on the helper that q0 and q1 are both 1
    (3, [2, 4]),  # CCX: so this checks q0, q1 and q2
    (4, [0, 1]),  # CCX: put the helper back to 0
    (2, [0, 1]),  # CCX
    (1, [0]),  # CX
    (0, []),  # X
]


def run(number):
    bits = [number >> i & 1 for i in range(5)]
    for target, controls in CIRCUIT:
        if all(bits[control] for control in controls):
            bits[target] ^= 1
    return sum(bit << i for i, bit in enumerate(bits))


for number in range(16):
    result = run(number)
    print(f"{number:2} -> {result:2}")
    assert result == (number + 1) % 16
print("All 16 inputs are correct, and the helper ends at 0.")
