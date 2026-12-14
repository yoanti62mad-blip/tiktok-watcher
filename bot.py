import os
import json
import requests
import yt_dlp

WEBHOOK = os.environ["DISCORD_WEBHOOK"]

ACCOUNTS = [
    "secretacct89.0",
    "madisonchorones",
    "maddiespamz7325"
]

STATE_FILE = "seen.json"


def load_state():
    try:
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def notify(username, video):
    video_id = video.get("id")

    url = video.get("webpage_url")

    if not url and video_id:
        url = f"https://www.tiktok.com/@{username}/video/{video_id}"

    if not video_id or not url:
        return

    payload = {
        "embeds": [{
            "title": f"New TikTok from @{username}",
            "description": video.get("title") or "New video detected!",
            "url": url,
            "color": 16711680,
            "footer": {
                "text": "TikTok Watcher"
            }
        }]
    }

    response = requests.post(WEBHOOK, json=payload, timeout=20)
    response.raise_for_status()


def check_account(username, state):
    print(f"Checking @{username}")

    options = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
        "playlistend": 30
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            data = ydl.extract_info(
                f"https://www.tiktok.com/@{username}",
                download=False
            )

        entries = data.get("entries") or []

        videos = [
            video for video in entries
            if video and video.get("id")
        ]

        current = {video["id"] for video in videos}

        if username not in state:
            state[username] = list(current)
            print("Initial account setup completed")
            return

        previous = set(state[username])

        new_videos = [
            video for video in videos
            if video["id"] not in previous
        ]

        for video in reversed(new_videos):
            notify(username, video)
            print(f"New video detected: {video['id']}")

        state[username] = list(
            dict.fromkeys(list(current) + list(previous))
        )[:200]

    except Exception as e:
        print(f"Could not check @{username}: {e}")


def main():
    state = load_state()

    for username in ACCOUNTS:
        check_account(username, state)

    save_state(state)


if __name__ == "__main__":
    main()
