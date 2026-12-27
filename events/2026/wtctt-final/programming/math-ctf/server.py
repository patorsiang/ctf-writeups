"""Practice server with the same kinds of questions as Math CTF.

Usage: python3 server.py, then connect to 127.0.0.1 port 13370
"""
import random
import socketserver
import time

QUESTIONS = 50
SECONDS = 120


def maths_question():
    a, b, c = random.randint(10**9, 10**12), random.randint(2, 99), random.randint(1, 10**6)
    return random.choice([
        (f"(({a} * {b}) - {c})", a * b - c),
        (f"(({a * b} / {b}) + {c})", a + c),
        (f"(({c} ^ 4) - {b})", c**4 - b),
        (f"(sqrt({a * a}) - {c})", a - c),
        (f"(sin(90) + {c})", 1 + c),
        (f"(cos(270) + {c})", c),
        (f"(tan(180) + {c})", c),
    ])


class Quiz(socketserver.StreamRequestHandler):
    def say(self, text):
        self.wfile.write(text.encode())

    def handle(self):
        start = time.monotonic()
        self.say(f"Answer {QUESTIONS} questions in {SECONDS} seconds. One wrong answer ends the run.\n\n")
        not_maths = random.randint(1, QUESTIONS)
        for number in range(1, QUESTIONS + 1):
            if number == not_maths:
                question, expected = "Human check. What is your favourite colour?", None
            else:
                question, expected = maths_question()
            self.say(f"Q{number}: {question} = ")
            answer = self.rfile.readline(100).decode(errors="replace").strip()
            if time.monotonic() - start > SECONDS:
                return self.say("Too slow.\n")
            if not answer or (expected is not None and answer != str(expected)):
                return self.say("Wrong answer.\n")
        self.say("Correct! You win.\n")


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", 13370), Quiz) as server:
        print("Practice server on 127.0.0.1 port 13370. Press Ctrl+C to stop.")
        server.serve_forever()
