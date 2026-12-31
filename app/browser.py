from playwright.sync_api import sync_playwright, Error

def collect_website_text(website: str) -> str:
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)

            try:
                page = browser.new_page()

                page.goto(website, wait_until="domcontentloaded", timeout=30000)
                return page.locator("body").inner_text(timeout=10000)
            finally:
                browser.close()
    except Error as e:
        print(f"Website collection failed for {website}: {e}")
        return ""
