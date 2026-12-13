# MathAccess

**MathAccess** is an offline-first accessibility tool that helps visually impaired students navigate mathematical expressions and step-by-step derivations using keyboard tree-walking and screen-reader speech descriptions.

## Features

- **Structured Equation AST (`math_access.py`)**: Parses LaTeX / algebraic expressions (`\frac{...}{...}`, `\sqrt{...}`, `^{...}`, `=`, `+`, `-`, `*`, parentheses) into a navigable semantic tree.
- **Screen-Reader Speech Descriptions**: Generates clear, unambiguous spoken English for any subtree (e.g. `"fraction with numerator x plus 1, and denominator 2"`).
- **Keyboard Tree Navigation (`Navigator`)**:
  - `Down` — descend into first sub-expression
  - `Up` — ascend to parent expression
  - `Right` / `Left` — move to next / previous sibling term
  - `Step Next` / `Step Prev` — walk through multi-step derivations
- **Offline ARIA-Live Web UI (`index.html`)**: Zero external dependencies; works offline in any browser with VoiceOver, NVDA, or JAWS.

## Quick Start

```bash
python3 -m unittest -v test_math_access.py
python3 math_access.py --expr "\frac{-b + \sqrt{b^{2} - 4ac}}{2a}"
```

Or open `index.html` directly in your browser.

## License

MIT
