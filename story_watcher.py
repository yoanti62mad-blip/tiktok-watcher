import asyncio
from playwright.async_api import async_playwright

ACCOUNTS = [
    "secretacct89.0",
    "madisonchorones",
    "maddiespamz7325",
    "ubglookers"
]


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page(
            viewport={"width": 1280, "height": 900},
            locale="en-US"
        )

        page.on(
            "response",
            lambda r: print(
                f"HTTP {r.status}: {r.url[:150]}"
            ) if "tiktok.com/api/" in r.url else None
        )

        page.on(
            "requestfailed",
            lambda r: print(
                f"FAILED: {r.url[:150]} | {r.failure}"
            ) if "tiktok.com" in r.url else None
        )

        for username in ACCOUNTS:
            print(f"\n========== @{username} ==========")

            try:
                response = await page.goto(
                    f"https://www.tiktok.com/@{username}",
                    wait_until="domcontentloaded",
                    timeout=60000
                )

                print(
                    "HTTP STATUS:",
                    response.status if response else "No response"
                )

                await page.wait_for_timeout(10000)

                print("TITLE:", await page.title())
                print("URL:", page.url)

                text = await page.locator("body").inner_text()

                print("PAGE TEXT:")
                print(text[:2500])

                links = await page.locator(
                    "a[href]"
                ).evaluate_all(
                    "(els) => els.map(e => e.href)"
                )

                print("VIDEO/STORY LINKS:")

                matches = [
                    link for link in links
                    if "/video/" in link or "/story/" in link
                ]

                print(
                    "\n".join(matches)
                    if matches else "None found"
                )

            except Exception as e:
                print("ERROR:", repr(e))

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
