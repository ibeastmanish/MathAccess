"""Optional offline UI checks. Requires Python Playwright and Chromium."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    page = browser.new_page(offline=True, viewport={"width": 340, "height": 780})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(Path("index.html").resolve().as_uri())
    expr = page.locator("#expr")
    status = page.get_by_role("status")
    assert "b squared minus 4 times a times c" in status.inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expr.fill(r"\frac{x+1}{\sqrt{y^{2}+1}}")
    expr.press("Enter")
    assert page.locator("#navRegion").evaluate("e=>e===document.activeElement")
    for key, label in [("Down","Numerator"),("Right","Denominator"),("Down","Radicand"),
                       ("Down","Left of plus"),("Down","Base"),("Right","Exponent")]:
        page.keyboard.press("Arrow"+key)
        assert label in page.locator("#path").inner_text().split(" / ")[-1]
    page.locator("#downBtn").click()
    assert "No smaller parts" in status.inner_text()
    page.locator("#leftBtn").click()
    assert "Base" in status.inner_text()
    page.locator("#upBtn").click()
    assert "y squared" in status.inner_text()
    expr.fill("x+(")
    expr.press("Enter")
    assert expr.get_attribute("aria-invalid") == "true"
    assert page.get_by_role("alert").inner_text()
    assert "y squared" not in status.inner_text()
    expr.fill("2(x+3)=8")
    expr.press("Enter")
    assert "times open parenthesis" in status.inner_text() and "equals 8" in status.inner_text()
    assert not errors, errors
    browser.close()
    print("Offline Chromium checks passed.")
