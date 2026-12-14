import os
import asyncio
import requests
from datetime import datetime, timezone
from playwright.async_api import async_playwright

WEBHOOK = os.environ.get("DISCORD_WEBHOOK")

ACCOUNTS = [
    "secretacct89.0",
    "madisonchorones",
    "maddiespamz7325",
    "ubglookers"
]


def send_discord_report(results):
    if not WEBHOOK:
        raise RuntimeError("DISCORD_WEBHOOK secret is missing")

    description = "\n\n".join(results)

    payload = {
        "embeds": [{
            "title": "TikTok Story Watcher Report",
            "description": description[:4000],
            "color": 16711680,
            "footer": {
                "text": "TikTok Watcher"
            },
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }]
    }

    response = requests.post(
        WEBHOOK,
        json=payload,
        timeout=20
    )

    print("Discord status:", response.status_code)
    response.raise_for_status()


async def check_accounts():
    results = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page(
            viewport={"width": 1280, "height": 900},
            locale="en-US"
        )

        for username in ACCOUNTS:
            print(f"Checking @{username}")

            try:
                response = await page.goto(
                    f"https://www.tiktok.com/@{username}",
                    wait_until="domcontentloaded",
                    timeout=60000
                )

                status = (
                    response.status
                    if response else "No response"
                )

                await page.wait_for_timeout(5000)

                title = await page.title()
                text = await page.locator("body").inner_text()

                if status == 403:
                    result = (
                        f"⚠️ **@{username}**\n"
                        "TikTok returned HTTP 403. "
                        "Profile could not be checked."
                    )

                elif status != 200:
                    result = (
                        f"⚠️ **@{username}**\n"
                        f"HTTP status: {status}"
                    )

                elif (
                    "something went wrong" in text.lower()
                    or "sorry about that" in text.lower()
                ):
                    result = (
                        f"⚠️ **@{username}**\n"
                        "TikTok displayed an error page."
                    )

                else:
                    result = (
                        f"✅ **@{username}**\n"
                        "Profile page loaded successfully.\n"
                        "Story availability was not confirmed."
                    )

                print(result)
                results.append(result)

            except Exception as error:
                result = (
                    f"❌ **@{username}**\n"
                    f"Check failed: {str(error)[:300]}"
                )

                print(result)
                results.append(result)

        await browser.close()

    return results


async def main():
    results = await check_accounts()
    send_discord_report(results)


if __name__ == "__main__":
    asyncio.run(main())
