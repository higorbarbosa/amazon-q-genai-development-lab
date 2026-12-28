"""Optional UI smoke test. Run after lab.py report with Playwright Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as runner:
    browser = runner.chromium.launch()
    page = browser.new_page(viewport={"width": 1536, "height": 900}, device_scale_factor=2)
    page.goto(Path("supportdesk.html").resolve().as_uri())
    buttons = page.get_by_role("button")
    assert buttons.count() >= 3
    for index in range(3):
        buttons.nth(index).click()
        assert buttons.nth(index).get_attribute("aria-pressed") == "true"
        assert page.locator("article code").inner_text()
        assert page.locator("section p").inner_text()
        assert page.locator("mark").inner_text() == "Awaiting human review"
        page.screenshot(path=f"review-{index+1}.png",full_page=True)
    page.locator("summary").click()
    assert '"requiresHumanReview": true' in page.locator("pre").inner_text()
    page.screenshot(path="review-data.png",full_page=True)
    browser.close()
