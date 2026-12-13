# MathAccess

Offline prototype for exploring a single equation with the keyboard. Open `index.html` locally. Enter an equation and choose **Load equation** to focus the reading area. Press Down for the first part, Up for the parent, and Right or Left for adjacent parts. Alternatively use the named buttons with Tab and Enter. The path announces context such as numerator, denominator, base and exponent. There is no network service or speech recording.

## Try it

- Load `\frac{x+1}{2}`. Press Down for the numerator, Right for the denominator, and Up to return to the fraction.
- Load `\sqrt{a^{2}+b^{2}}`. Press Down to inspect the radicand.
- Load an unfinished fraction and check that an error replaces the previous reading. Fix the input and try again.

The browser handles variables, decimal numbers, grouped expressions, products, addition, subtraction, equality, powers, square roots and fractions. Use braces for fraction arguments and compound exponents. This is a small subset of LaTeX. It does not verify arithmetic, support every command, or navigate between derivation steps. The browser and CLI use separate parsers.

## Checks

```sh
python3 -m unittest discover -v
python3 math_access.py --expr '\frac{-b + \sqrt{b^{2} - 4ac}}{2a}'
```

The CLI prints speech text. Actual speech depends on your assistive technology. To run the optional UI checks, install Python Playwright and its Chromium browser or supply a local Chromium path via CHROMIUM_PATH. Then run `python3 check_browser.py` from this folder. Chromium operates offline during the test.

Keyboard automation checks reading order in the DOM and focus behavior only. User sessions with screen readers are still needed. See [the usability checklist](USABILITY.md).

MIT
