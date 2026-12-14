import os
import json
import requests
from playwright.sync_api import sync_playwright

WEBHOOK = os.environ["DISCORD_WEBHOOK"]

ACCOUNTS = [
    "secretacct89.0",
    "madisonchorones",
    "maddiespamz7325"
]

STATE_FILE = "stories_seen.json"


def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except:
        return {}


def save_state(data):
    with open(STATE_FILE, "w") as f:
        json.dump(data, f, indent=2)


def notify(username, message):
    requests.post(
        WEBHOOK,
        json={
            "embeds": [{
                "title": "TikTok Story detected",
                "description": message,
                "url": f"https://www.tiktok.com/@{username}",
                "color": 16711680
            }]
        },
        timeout=20
    ).raise_for_status()


def main():
    state = load_state()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for username in ACCOUNTS:
            page = browser.new_page()

            try:
                url = f"https://www.tiktok.com/@{username}"
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(5000)

                # Inspect publicly exposed Story indicators
                indicators = page.locator(
                    '[aria-label*="story" i], '
                    '[title*="story" i], '
                    'a[href*="/story/"]'
                )

                count = indicators.count()

                print(f"@{username}: {count} possible indicators")

                current = []

                for i in range(count):
                    element = indicators.nth(i)

                    current.append({
                        "tag": element.evaluate("(el) => el.tagName"),
                        "label": element.get_attribute("aria-label"),
                        "title": element.get_attribute("title"),
                        "href": element.get_attribute("href")
                    })

                previous = state.get(username, [])

                if current and current != previous:
                    print(f"Possible new Story indicator: @{username}")

                    if previous:
                        notify(
                            username,
                            f"A possible new Story indicator appeared on @{username}."
                        )

                state[username] = current

            except Exception as e:
                print(f"Error checking @{username}: {e}")

            finally:
                page.close()

        browser.close()

    save_state(state)


if __name__ == "__main__":
    main()
