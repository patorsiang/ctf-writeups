"""Answer a maths quiz that a server sends over a socket.

Usage: python3 solve.py HOST PORT
"""
import ast
import math
import operator
import re
import socket
import sys

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.floordiv,  # every answer is a whole number
    ast.Pow: operator.pow,  # shortcut: no size limit, add one for a server you do not trust
}
FUNCTIONS = {
    "sqrt": math.isqrt,
    "sin": lambda degrees: round(math.sin(math.radians(degrees))),
    "cos": lambda degrees: round(math.cos(math.radians(degrees))),
    "tan": lambda degrees: round(math.tan(math.radians(degrees))),
}
QUESTION = re.compile(r"Q\d+: (.+?)\s*=\s*\Z")


def calculate(text):
    """Work out one question. Text that is not simple maths raises an error."""

    def value(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](value(node.left), value(node.right))
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") in FUNCTIONS and len(node.args) == 1:
            return FUNCTIONS[node.func.id](value(node.args[0]))
        raise ValueError(f"not maths: {text}")

    return value(ast.parse(text.replace("^", "**"), mode="eval").body)


def main(host, port):
    with socket.create_connection((host, int(port)), timeout=10) as server:
        unread = ""
        while data := server.recv(4096):
            text = data.decode(errors="replace")
            print(text, end="", flush=True)
            unread += text
            question = QUESTION.search(unread)
            if not question:
                continue
            try:
                answer = calculate(question[1])
                print(answer)
            except (SyntaxError, ValueError):
                answer = input()
            server.sendall(f"{answer}\n".encode())
            unread = ""


if __name__ == "__main__":
    main(*sys.argv[1:])
