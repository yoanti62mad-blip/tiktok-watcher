```python
import asyncio
from playwright.async_api import async_playwright

ACCOUNTS = [
    "secretacct89.0",
    "madisonchorones",
    "maddiespamz7325"
]

async def inspect_profile(page, username):
    url = f"https://www.tiktok.com/@{username}"

    print(f"\n{'=' * 55}")
    print(f"CHECKING @{username}")
    print(f"{'=' * 55}")

    page.on(
        "response",
        lambda response: print(
            f"HTTP {response.status}: {response.url[:180]}"
        )
        if "tiktok.com/api/" in response.url else None
    )

    page.on(
        "requestfailed",
        lambda request: print(
            f"FAILED: {request.url[:180]} | {request.failure}"
        )
        if "tiktok.com" in request.url else None
    )

    try:
        response = await page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        print(
            "PROFILE HTTP STATUS:",
            response.status if response else "No response"
        )

        await page.wait_for_timeout(10000)

        print("PAGE TITLE:", await page.title())
        print("FINAL URL:", page.url)

        text = await page.locator("body").inner_text()
        print("\nPAGE TEXT:")
        print(text[:3000])

        links = await page.locator("a[href]").evaluate_all(
            "(elements) => elements.map(element => element.href)"
        )

        print("\nVIDEO AND STORY LINKS:")

        found = False

        for link in links:
            if "/video/" in link or "/story/" in link:
                print(link)
                found = True

        if not found:
            print("No video or story links found.")

        html = await page.content()

        print(
            "\nSTORY WORD IN HTML:",
            "story" in html.lower()
        )

        if "Something went wrong" in text:
            print("\nWARNING: TikTok did not load the profile correctly.")

    except Exception as error:
        print("PROFILE ERROR:", repr(error))


async def main():
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True
        )

        page = await browser.new_page(
            viewport={"width": 1280, "height": 900},
            locale="en-US"
        )

        page.set_default_timeout(20000)

        for username in ACCOUNTS:
            await inspect_profile(page, username)

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
```
