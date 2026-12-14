?:::
```python
import asyncio
from playwright.async_api import async_playwright

ACCOUNTS = [
    "secretacct89.0",
    "madisonchorones",
    "maddiespamz7325"
]

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for username in ACCOUNTS:
            print(f"\n========== @{username} ==========")

            try:
                await page.goto(
                    f"https://www.tiktok.com/@{username}",
                    wait_until="domcontentloaded",
                    timeout=60000
                )

                await page.wait_for_timeout(8000)

                print("PAGE TITLE:", await page.title())
                print("PAGE URL:", page.url)

                text = await page.locator("body").inner_text()
                print("PAGE TEXT:", text[:2500])

                links = await page.locator("a[href]").evaluate_all(
                    "(els) => els.map(e => e.href)"
                )

                print("VIDEO/STORY LINKS:")
                for link in links:
                    if "/video/" in link or "/story/" in link:
                        print(link)

                html = await page.content()
                print("STORY WORD IN HTML:", "story" in html.lower())

            except Exception as e:
                print("ERROR:", str(e))

        await browser.close()

asyncio.run(main())
```
