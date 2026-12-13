#!/usr/bin/env python3
"""MathAccess: AST-based keyboard & screen-reader math expression navigator."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field


@dataclass
class MathNode:
    kind: str  # "group" | "binop" | "frac" | "sqrt" | "sup" | "atom"
    label: str
    children: list[MathNode] = field(default_factory=list)

    def to_speech(self) -> str:
        if self.kind == "atom":
            return _speak_atom(self.label)
        if self.kind == "frac" and len(self.children) == 2:
            return (
                f"fraction with numerator {self.children[0].to_speech()}, "
                f"and denominator {self.children[1].to_speech()}"
            )
        if self.kind == "sqrt" and len(self.children) == 1:
            return f"square root of {self.children[0].to_speech()}"
        if self.kind == "sup" and len(self.children) == 2:
            base = self.children[0].to_speech()
            exp = self.children[1].to_speech()
            if exp == "2":
                return f"{base} squared"
            if exp == "3":
                return f"{base} cubed"
            return f"{base} to the power of {exp}"
        if self.kind == "binop" and len(self.children) == 2:
            op_word = {
                "+": "plus",
                "-": "minus",
                "*": "times",
                "=": "equals",
            }.get(self.label, self.label)
            return f"{self.children[0].to_speech()} {op_word} {self.children[1].to_speech()}"
        if self.kind == "group":
            if self.label == "parentheses":
                return "open parenthesis " + self.children[0].to_speech() + " close parenthesis"
            if len(self.children) == 1:
                return self.children[0].to_speech()
            separator = " times " if self.label == "product" else " "
            return separator.join(c.to_speech() for c in self.children)
        return self.label


def _speak_atom(s: str) -> str:
    return {
        "\\pm": "plus or minus",
        "\\times": "times",
        "\\cdot": "times",
    }.get(s, s)


class _Parser:
    def __init__(self, src: str) -> None:
        self.src = src.strip()
        self.pos = 0

    def peek(self) -> str:
        self._skip_ws()
        return self.src[self.pos] if self.pos < len(self.src) else ""

    def _skip_ws(self) -> None:
        while self.pos < len(self.src) and self.src[self.pos].isspace():
            self.pos += 1

    def parse_equation(self) -> MathNode:
        left = self.parse_expr()
        if self.peek() == "=":
            self.pos += 1
            right = self.parse_expr()
            return MathNode("binop", "=", [left, right])
        return left

    def parse_expr(self) -> MathNode:
        node = self.parse_term()
        while self.peek() in {"+", "-"} or self.src.startswith(r"\pm", self.pos):
            op = self.peek()
            if op == "\\":
                op = "plus or minus"
                self.pos += 3
            else:
                self.pos += 1
            rhs = self.parse_term()
            node = MathNode("binop", op, [node, rhs])
        return node

    def parse_term(self) -> MathNode:
        items = [self.parse_power()]
        while True:
            ch = self.peek()
            if self.src.startswith(r"\pm", self.pos):
                break
            if self.src.startswith((r"\times", r"\cdot"), self.pos):
                self.pos += 6 if self.src.startswith(r"\times", self.pos) else 5
                items.append(self.parse_power())
            elif ch == "*":
                self.pos += 1
                items.append(self.parse_power())
            elif ch and ch not in {"+", "-", "=", "}", ")"}:
                items.append(self.parse_power())
            else:
                break
        if len(items) == 1:
            return items[0]
        return MathNode("group", "product", items)

    def parse_power(self) -> MathNode:
        if self.peek() == "-":
            self.pos += 1
            return MathNode("group", "negative", [MathNode("atom", "negative"), self.parse_power()])
        base = self.parse_primary()
        if self.peek() == "^":
            self.pos += 1
            exp = self.parse_primary()
            return MathNode("sup", "^", [base, exp])
        return base

    def parse_primary(self) -> MathNode:
        ch = self.peek()
        if not ch or ch in {"}", ")", "+", "*", "^", "=", "-"}:
            raise ValueError(f"Expected a term at character {self.pos + 1}")
        if ch == "{":
            self.pos += 1
            inner = self.parse_equation()
            if self.peek() != "}":
                raise ValueError("Missing closing brace")
            self.pos += 1
            return inner
        if ch == "(":
            self.pos += 1
            inner = self.parse_equation()
            if self.peek() != ")":
                raise ValueError("Missing closing parenthesis")
            self.pos += 1
            return MathNode("group", "parentheses", [inner])
        if ch == "\\":
            return self._parse_command()
        if ch.isdigit():
            start = self.pos
            while self.pos < len(self.src) and (self.src[self.pos].isdigit() or self.src[self.pos] == "."):
                self.pos += 1
            return MathNode("atom", self.src[start:self.pos])
        if ch:
            self.pos += 1
            return MathNode("atom", ch)
        return MathNode("atom", "")

    def _parse_command(self) -> MathNode:
        start = self.pos
        self.pos += 1
        while self.pos < len(self.src) and self.src[self.pos].isalpha():
            self.pos += 1
        cmd = self.src[start:self.pos]
        if cmd == "\\frac":
            num = self.parse_primary()
            den = self.parse_primary()
            return MathNode("frac", "fraction", [num, den])
        if cmd == "\\sqrt":
            arg = self.parse_primary()
            return MathNode("sqrt", "sqrt", [arg])
        raise ValueError(f"Unsupported command {cmd}")


def parse_math(expr: str) -> MathNode:
    parser = _Parser(expr)
    root = parser.parse_equation()
    if parser.peek():
        raise ValueError(f"Unexpected input at character {parser.pos + 1}")
    return root


class MathNavigator:
    """Keyboard-style tree navigator over a parsed [`MathNode`] AST."""

    def __init__(self, root: MathNode) -> None:
        self.root = root
        self.path: list[int] = []

    def current(self) -> MathNode:
        node = self.root
        for idx in self.path:
            node = node.children[idx]
        return node

    def down(self) -> bool:
        cur = self.current()
        if cur.children:
            self.path.append(0)
            return True
        return False

    def up(self) -> bool:
        if self.path:
            self.path.pop()
            return True
        return False

    def right(self) -> bool:
        if not self.path:
            return False
        parent = self.root
        for idx in self.path[:-1]:
            parent = parent.children[idx]
        if self.path[-1] + 1 < len(parent.children):
            self.path[-1] += 1
            return True
        return False

    def left(self) -> bool:
        if self.path and self.path[-1] > 0:
            self.path[-1] -= 1
            return True
        return False

    def announce(self) -> str:
        node = self.current()
        depth = len(self.path)
        return f"[Level {depth} | {node.kind}] {node.to_speech()}"


def main() -> None:
    parser = argparse.ArgumentParser(description="MathAccess CLI equation speech generator.")
    parser.add_argument("--expr", required=True, help="LaTeX or algebraic expression")
    args = parser.parse_args()

    try:
        ast = parse_math(args.expr)
    except ValueError as error:
        parser.error(str(error))
    nav = MathNavigator(ast)
    print(nav.announce())


if __name__ == "__main__":
    main()
